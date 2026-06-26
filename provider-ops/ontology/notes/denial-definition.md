# Denial rate & clean claims — the governed definition

**Status:** Adopted · **Surface:** `denial_rate.tql`

The revenue-cycle health signal: how much of what was billed got denied. Reads the **charge** grain
(1 row / rev-cycle line — `notes/grain.md`). The recurring trap is the grain (lines vs. claims) and
the dollar-vs-count basis.

## Denial rate = denied billed dollars / total billed over the post-date window

```
billed         = SUM(c.billed_amount)
denied_billed  = SUM(billed_amount WHERE denial_flag)
denial_rate    = denied_billed / billed                  -- the headline (dollar-weighted)
charges        = COUNT(*)
denied_charges = COUNT(denial_flag)                       -- the count complement
```

over charge lines whose `post_date` falls in `[window_start, window_end]`, optionally by `payer_type`.

- **Headline is dollar-weighted** — `denied_billed / billed`. A denied $80k surgical claim matters
  more than a denied $40 lab line, so the governed denial rate weights by `billed_amount`. The
  charge-count complement (`denied_charges / charges`) is reported alongside for the count view.
- **Clean-claim rate is the complement** — `1 − denial_rate` on the dollar basis (or
  `1 − denied_charges/charges` on the count basis). "Clean claim" = billed and not denied; this is the
  rev-cycle efficiency headline executives ask for.
- **Windowed on `post_date`** — the cohort of charges *posted* in the period.

A reported denial rate without "denied billed $ / total billed, post-date windowed, for period X,
which payer" stated is unfooted — and say dollar-weighted vs. count.

## Rejected / alternative definitions (name which you mean)

- **Dollar-weighted vs. claim-count denial rate.** The governed headline is **dollar-weighted**; the
  count rate (`denied_charges / charges`) is a different number (usually lower, since denials skew to
  smaller lines or vice-versa). The surface returns both — name which you report.
- **Line grain vs. claim grain.** `charge` is one row per **line**. A claim has many lines, and a
  claim can be partially denied (some lines paid, some denied). The governed rate is **line/charge
  level**. A *claim-level* denial rate (share of claims with ≥1 denied line) is a different, higher
  number — confirm whether the source gives a claim identifier before computing it; the reference
  model is line-grained.
- **Initial vs. final denials.** A denied line is often appealed and later paid. `denial_flag` here is
  a point-in-time flag — confirm on re-point whether it reflects the **initial** denial or the
  **final** (post-appeal) status. Initial-denial rate and net/final-denial rate are different KPIs
  (gross vs. net denials); name which the flag captures.
- **Denial rate vs. write-off / non-collection.** A denial is a payer rejection; a write-off is
  revenue given up. The governed metric is denials (`denial_flag`), not write-offs — don't conflate.
- **Clean-claim "first-pass" vs. eventual.** First-pass clean-claim (paid without ever being denied)
  differs from eventual resolution (paid after appeal). The complement here mirrors whatever
  `denial_flag` captures — state which.

## On re-point
Confirm the `charge` grain (line vs. claim) and whether a claim identifier exists for claim-level
rates; confirm `denial_flag` semantics (initial vs. final, and whether partial denials flag the line
or the claim); confirm `billed_amount` is gross charges and `payer_type` domain for the payer cut; and
confirm `post_date` is the right window key (vs. service date or remit date). Dry-run before
benchmarking.
