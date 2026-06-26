# Field targeting — reach, frequency, deciles, and call effectiveness

**Status:** Adopted · **Surfaces:** `reach_frequency.tql`, `decile_coverage.tql`, `rx_per_call.tql`, `sample_to_script.tql`

How the field force is deployed and whether it's working. Four related surfaces.

## Decile = where the volume is
Prescribers are ranked 1–10 by prescribing volume in the relevant market (10 = highest). Volume is
heavily concentrated — **deciles 8–10 often drive the majority of scripts**. `decile_coverage` asks:
of those high-value prescribers, how many write our brand? Low coverage of high deciles is the
clearest growth gap.

## Reach & frequency = deployment
- **Reach** = share of *target* prescribers called ≥1×. Are we covering the target list?
- **Frequency** = avg calls per reached prescriber. Are we calling enough to matter (without
  over-calling a few)?
- Reported against the **target** list (`target_tier`), not all HCPs — calling non-targets is waste.

## Call effectiveness — correlation, not causation
- `rx_per_call` (TRx / details) and `sample_to_script` (samples / NRx) are **response proxies**, not
  causal. High Rx-per-call can mean good targeting *or* calling prescribers who'd write anyway.
  Treat as directional; isolate promotional lift with a proper test/control or matched design.
- **Sampling** (`sample_to_script`): a high ratio = sampling without conversion. Samples are
  compliance-tracked (PDMA — `governance-hcp-pii.md` §3); this surface is aggregate.

## Governance
All targeting surfaces aggregate to segment/decile/territory by default. Named-prescriber detail is
gated (`ana.md`), and targeting must stay within anti-kickback / promotional-compliance bounds
(`governance-hcp-pii.md` §5).
