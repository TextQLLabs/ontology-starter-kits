#!/usr/bin/env python3
"""Find slice filters that reach only part of a metric. No warehouse or answer key needed.

A metric filtered to one state, segment or study may depend only on that slice's data. For
every optional filter in every kit, this computes the metric on a synthetic database, removes
all other slices' entities and what hangs off them, and computes it again. If a number moves,
data from outside the slice is in the answer.

    pip install duckdb sqlglot
    python tools/check_slice_isolation.py                # exit code 1 if any filter leaks
    python tools/check_slice_isolation.py --mutate       # also delete each filter use in turn
                                                         # and report how many are caught

This can show that a leak exists, not that none does. It covers optional `column = ${param}`
filters; it does not check date windows, join grain or whether a definition is right.
"""

from __future__ import annotations
import argparse, collections, importlib.util, json, math, random, re, sys
from pathlib import Path
import duckdb, sqlglot
from sqlglot import exp
from sqlglot.optimizer.scope import traverse_scope

sys.dont_write_bytecode = True   # importing a kit's validator should leave no files behind
SLICES = ("A", "B", "C")
# A slice column hidden inside a subquery backing: (kit, param) -> physical (table, column).
OWNER = {("healthcare", "state"): ("tuva.eligibility", "fips_state_abbreviation")}
# Columns the kits' queries never name but that link a child to its parent.
LINKS = {"wealth": {"custody.account": ["account_id", "client_id"], "custody.client": ["client_id"]},
         "healthcare": {"tuva.member_months": ["person_id"], "tuva.eligibility": ["person_id"]}}
# Codes the SQL only touches through functions, so no literal reveals them.
VALUES = {"normalized_code": ["E11.9", "E10.1", "I10"], "icd10cm_code": ["E119", "E101", "I10"],
          "serious": [True, False], "planned_enrollment": [10.0, 20.0], "hcc": ["37", "38"], "excluded_hcc": ["38"], "superior_hcc": ["37"]}
NUMERIC = re.compile(r"amount|sales|value|premium|loss|reserve|expense|income|rent|price|principal|"
                     r"balance|lives|dv01|var_|weight|coeff|days|trx|nrx|nbrx|commission|rank|length|"
                     r"units|qty|quantity|fee_amount|cost|sqft|square")
DATE = re.compile(r"date|month$|_in$|_ts$|_at$")


def load_kit(root: Path, kit: str):
    src = root / kit / "validation" / "validate_tql.py"
    if not src.exists():
        src = root / "healthcare" / "validation" / "validate_tql.py"
    spec = importlib.util.spec_from_file_location(f"v_{kit.replace('-', '_')}", src)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    mod.SCHEMA_TQL = root / kit / "ontology" / "schema.tql"
    return mod


def render(mod, text: str, overrides: dict) -> str:
    params = mod.parse_params(text)
    for k, v in overrides.items():
        params[k]["default"] = v
    lets = {n: b for n, e in mod.parse_lets(text).items() if (b := mod.eval_let(e, params)) is not None}
    body = re.search(r"\bin\s+sql''(.*)''", mod.strip_comments(text), re.S).group(1)
    errors: list = []
    sql = mod.substitute(body, lets, params, mod.parse_schema_backings(), errors, "q")
    if errors or "${" in sql:
        raise ValueError(f"render: {errors or sql}")
    sql = re.sub(r"DATEDIFF\(\s*((?:DATE\s*'[^']*')|[\w.]+)\s*,\s*((?:DATE\s*'[^']*')|[\w.]+)\s*\)", r"date_diff('day', \2, \1)", sql, flags=re.I)
    return sql.replace("unix_timestamp(", "epoch(").strip()


def slice_params(mod, text: str) -> dict:
    """Optional string params used as `column = ${param}`: {param: column}."""
    out = {}
    for name, p in mod.parse_params(text).items():
        if p["type"] == "String?" and p["default"] is None:
            m = re.search(r"(?:\w+\.)?(\w+)\s*=\s*\$\{" + name + r"\}", mod.strip_comments(text))
            if m:
                out[name] = m.group(1)
    return out


def requirements(sqls: list[str]):
    """Physical tables, their columns, and the string literals each column is compared to."""
    cols, lits = collections.defaultdict(set), collections.defaultdict(set)
    kinds: dict = {}
    for sql in sqls:
        for scope in traverse_scope(sqlglot.parse_one(sql, read="duckdb")):
            tables = {a: f"{s.db}.{s.name}" for a, s in scope.sources.items() if isinstance(s, exp.Table)}
            for t in tables.values():
                cols[t]
            for c in scope.columns:
                t = tables.get(c.table) if c.table else (next(iter(tables.values())) if len(scope.sources) == 1 and tables else None)
                if not t:
                    continue
                cols[t].add(c.name.lower())
                par = c.parent
                if c.find_ancestor(exp.Sum, exp.Avg, exp.Stddev, exp.Abs) and isinstance(par, (exp.Sum, exp.Avg, exp.Stddev, exp.Abs, exp.Mul, exp.Div, exp.Add, exp.Sub, exp.Paren)):
                    kinds.setdefault((t, c.name.lower()), 'num')
                if isinstance(par, (exp.Div, exp.Mul)):
                    kinds.setdefault((t, c.name.lower()), 'num')
                if isinstance(par, (exp.And, exp.Where, exp.Not, exp.If)) and par.args.get('true') is not c:
                    kinds[t, c.name.lower()] = 'bool'
                if isinstance(par, (exp.EQ, exp.NEQ, exp.In)):
                    lits[t, c.name.lower()] |= {x.this for x in par.find_all(exp.Literal)
                                               if x.is_string and not re.match(r'\d{4}-\d\d-\d\d', x.this)}
    return cols, lits, kinds


def parent_of(key: str, tables) -> str | None:
    stem = key[:-3]
    alias = {"person": "eligibility", "plan": "payer_plan"}.get(stem, stem)
    return next((t for t in tables if t.split(".")[1] == alias), None)


def generate(kit: str, cols: dict, lits: dict, kinds: dict, owner_cols: set[str], seed: int, n: int = 240):
    rng = random.Random(seed)
    for t, extra in LINKS.get(kit, {}).items():
        if t in cols:
            cols[t] |= set(extra)
    tables = sorted(cols)
    for t in tables:                                    # make every parent key exist on the parent
        for c in list(cols[t]):
            if c.endswith("_id") and (p := parent_of(c, tables)):
                cols[p].add(c)
    keys = {c: [f"{c[:-3]}{i}" for i in range(24)] for t in tables for c in cols[t] if c.endswith("_id")}
    rows: dict[str, list[dict]] = {}
    parents = {t: {c for c in cols[t] if c.endswith("_id") and parent_of(c, tables) == t} for t in tables}

    def depth(t, seen=()):
        ps = [parent_of(c, tables) for c in cols[t] if c.endswith("_id") and c not in parents[t]]
        return 1 + max((depth(p, (*seen, t)) for p in ps if p and p not in seen and p != t), default=0)

    for t in sorted(tables, key=depth):
        out = []
        pk = next(iter(parents[t]), None)
        for i in range(24 if pk else n):
            r = {}
            for c in sorted(cols[t]):
                if c == pk:
                    r[c] = keys[c][i]
                elif c.endswith("_id"):
                    r[c] = rng.choice(keys[c]) if parent_of(c, tables) or c in owner_cols else rng.choice(keys[c])
                elif c in owner_cols:
                    r[c] = SLICES[i % 3] if pk else rng.choice(SLICES)
                elif kinds.get((t, c)) == "bool" or re.match(r"is_|has_", c) or c.endswith("_flag"):
                    r[c] = rng.random() < (.2 if "charged" in c else .6)
                elif c in VALUES:
                    r[c] = rng.choice(VALUES[c])
                elif lits.get((t, c)):
                    r[c] = rng.choice(sorted(lits[t, c]) + ["other"])
                elif DATE.search(c):
                    r[c] = None
                elif kinds.get((t, c)) == "num" or NUMERIC.search(c):
                    r[c] = round(rng.uniform(1, 100), 2)
                else:
                    r[c] = rng.choice(["x", "y"])
            for c in cols[t]:                           # an attribute held by the parent is the parent's
                if c in owner_cols or c.endswith("_id"):
                    for k in [k for k in cols[t] if k.endswith("_id") and k != c]:
                        p = parent_of(k, tables)
                        if p and p != t and c in cols[p] and p in rows and c != pk:
                            r[c] = next(x[c] for x in rows[p] if x[k] == r[k])
            out.append(r)
        for i, x in enumerate(out):                     # fixed here, so removing rows moves no date
            for c in cols[t]:
                if x[c] is None:
                    x[c] = date_value(kit, c, i)
        rows[t] = out
    return rows


def date_value(kit: str, col: str, i: int) -> str | None:
    year = {"healthcare": 2018, "finserv": 2025}.get(kit, 2024)
    if re.search(r"close_date|closed_date", col):
        return None if i % 4 else f"{year}-06-15"
    if col == "expiration_date" and i % 2:
        return f"{year}-{1 + i % 12:02d}-20"
    if re.search(r"end|expiration|maturity", col):
        return f"{year + 1}-{1 + i % 12:02d}-28"
    if re.search(r"as_of_date|as_of_month|risk_date|period_month", col):
        return f"{year}-12-31"
    if re.search(r"start|effective|open", col):
        return f"{year}-{1 + i % 12:02d}-01"
    return f"{year}-{1 + i % 12:02d}-{1 + i % 27:02d}"


def materialize(con, rows, cols):
    for t, data in rows.items():
        s = t.split(".")[0]
        con.execute(f'CREATE SCHEMA IF NOT EXISTS "{s}"')
        defs = []
        for c in sorted(cols[t]):
            sample = next((r[c] for r in data if r[c] is not None), None)
            defs.append(f'"{c}" ' + ("DATE" if DATE.search(c) and (sample is None or re.match(r"\d{4}-", str(sample))) else "BOOLEAN" if isinstance(sample, bool)
                                       else "DOUBLE" if isinstance(sample, float) else "VARCHAR"))
        con.execute(f"CREATE OR REPLACE TABLE {t} ({', '.join(defs) or 'dummy INT'})")
        cs = sorted(cols[t])
        if cs:
            con.executemany(f"INSERT INTO {t} VALUES ({','.join('?' * len(cs))})",
                            [[r[c] for c in cs] for r in data])


def keep_only(rows: dict, cols: dict, column: str, value: str) -> dict:
    """The database with every entity outside the slice removed, and what hangs off it."""
    out = {t: [r for r in d if column not in r or r[column] == value] for t, d in rows.items()}
    changed = True
    while changed:
        changed = False
        for p in out:
            for k in [c for c in cols[p] if c.endswith("_id") and parent_of(c, out) == p]:
                alive = {r[k] for r in out[p]}
                for t in out:
                    if t != p and k in cols[t]:
                        kept = [r for r in out[t] if r[k] in alive]
                        changed |= len(kept) != len(out[t])
                        out[t] = kept
    return out


def fetch(con, sql):
    cur = con.execute(sql)
    names = [d[0] for d in cur.description]
    return names, sorted(cur.fetchall(), key=repr)


def close(a, b):
    if isinstance(a, (int, float)) and isinstance(b, (int, float)):
        return math.isclose(a, b, rel_tol=1e-9, abs_tol=1e-9)
    if a is None or b is None or isinstance(a, str) or isinstance(b, str):
        return a == b
    return math.isclose(float(a), float(b), rel_tol=1e-9, abs_tol=1e-9)


def check(root: Path, kit: str, name: str, text: str, seed: int = 7) -> list[dict]:
    """One finding dict per slice param of the query."""
    mod, findings = load_kit(root, kit), []
    sets = {n: re.findall(r'"([^"]+)"', p["type"]) for n, p in mod.parse_params(text).items() if p["type"].startswith("Set")}
    configs = [{}] + [{n: o} for n, os in sets.items() for o in os if o != mod.parse_params(text)[n]["default"]]
    for param, column in slice_params(mod, text).items():
        table_hint, column = OWNER.get((kit, param), (None, column))
        value = f"{column[:-3]}1" if column.endswith("_id") else SLICES[0]
        original = render(mod, (root / kit / "ontology" / "queries" / name).read_text(), {param: value})
        leaks, informative, errors = {}, False, []
        for config in configs:
            try:
                sql = render(mod, text, {**config, param: value})
                need = [render(mod, text, {**c, param: value}) for c in configs] + [original]
                cols, lits, kinds = requirements(need)
                if table_hint:
                    cols[table_hint].add(column)
                con = duckdb.connect()
                con.execute("CREATE MACRO months_between(a, b) AS date_diff('day', b, a) / 30.44")
                rows = generate(kit, cols, lits, kinds, {column}, seed)
                materialize(con, rows, cols)
                names, full = fetch(con, sql)
                materialize(con, keep_only(rows, cols, column, value), cols)
                _, only = fetch(con, sql)
            except Exception as exc:  # reported, never counted as a pass
                errors.append(f"{type(exc).__name__}: {str(exc)[:160]}")
                continue
            if any(v not in (None, 0) for r in full for v in r):
                informative = True
            if len(full) != len(only):
                leaks["(rows)"] = (len(full), len(only))
            else:
                for a, b in zip(full, only):
                    for n, x, y in zip(names, a, b):
                        if not close(x, y):
                            leaks.setdefault(n, (x, y))
        con = None
        findings.append(dict(kit=kit, query=name, param=param, leaks=leaks, errors=errors, informative=informative, configs=len(configs)))
    return findings


def mutants(mod, text: str):
    """The query with one use of a slice filter deleted, for every use: planted leaks."""
    for param in slice_params(mod, text):
        for m in re.finditer(r"^\s*(\w+)\s*=\s*if\s+" + param + r"\s*==\s*null", text, re.M):
            ref = "${" + m.group(1) + "}"
            uses = [u.start() for u in re.finditer(re.escape(ref), text)]
            for k, at in enumerate(uses):
                yield param, f"{m.group(1)} use {k + 1}/{len(uses)}", len(uses), text[:at] + text[at + len(ref):]


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--kits", type=Path, default=Path(__file__).resolve().parents[1],
                    help="the repository root (default: this one)")
    ap.add_argument("--mutate", action="store_true", help="plant leaks and measure how many are caught")
    ap.add_argument("--seeds", type=int, default=3, help="random databases to try per query")
    args = ap.parse_args()
    args.seeds = range(7, 7 + args.seeds)
    found, tested, skipped, planted, caught, missed = [], 0, [], 0, 0, []
    for path in sorted(args.kits.glob("*/ontology/queries/*.tql")):
        kit, text = path.parents[2].name, path.read_text()
        mod = load_kit(args.kits, kit)
        base = {f["param"]: f for f in check(args.kits, kit, path.name, text, args.seeds[0])}
        for seed in args.seeds[1:]:
            for f in check(args.kits, kit, path.name, text, seed):
                base[f["param"]]["leaks"] |= f["leaks"]
                base[f["param"]]["informative"] |= f["informative"]
        for f in base.values():
            if f["errors"] or not f["informative"]:
                skipped.append(f)
                continue
            tested += 1
            if f["leaks"]:
                found.append(f)
        if args.mutate:
            for param, label, uses, mutant in mutants(mod, text):
                b = base[param]
                if b["errors"] or not b["informative"] or b["leaks"]:
                    continue
                planted += 1
                r = next(x for x in check(args.kits, kit, path.name, mutant, args.seeds[0]) if x["param"] == param) \
                    if param in slice_params(mod, mutant) else None
                if r and r["errors"]:                   # deleting a join breaks the SQL: not a leak
                    planted -= 1
                elif r and r["leaks"]:
                    caught += 1
                else:
                    missed.append((kit, path.name, label, r and r["errors"]))
    print(f"tested {tested} slice filters; could not test {len(skipped)}")
    for f in found:
        print(f"LEAK {f['kit']}/{f['query']} [{f['param']}]: " + "; ".join(
            f"{n} is {x} with other slices present, {y} without" for n, (x, y) in f["leaks"].items()))
    for f in skipped:
        print("SKIP", f["kit"], f["query"], f["param"], f["errors"][:1] or "all results empty")
    if args.mutate:
        print(f"planted leaks caught: {caught}/{planted}")
        for m in missed:
            print("  MISSED", *m)
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main())
