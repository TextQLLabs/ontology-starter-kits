# Lab operations — throughput, QC, TAT, coverage, call rate, rework

**Status:** Adopted · **Surfaces:** `sample_throughput`, `qc_pass_rate`, `turnaround_time`,
`coverage_adequacy`, `call_rate`, `qc_fail_rerun_rate`

The genomics-lab operational health metrics. All sample/run-grain; none expose variant content.

- **Throughput** — samples received in a window, and how many reached reported vs failed. The volume KPI.
- **QC pass rate** — samples passing QC / samples with a QC result. The headline quality metric.
- **Turnaround (TAT)** — collection → result days, **average + p90**. Clinical labs run to a TAT SLA;
  the p90 (not just the mean) is what misses the SLA. Anchored on `result_date`.
- **Coverage adequacy** — % samples meeting the minimum depth (`min_coverage`). Under-coverage causes
  false negatives — set the threshold per assay (30x WGS vs 100x+ targeted panels; they're not comparable).
- **Call rate** — fraction of targeted sites confidently genotyped; % of samples ≥ threshold (default 0.95).
- **QC fail / rerun rate** — share failing QC = the rework signal (re-sequencing cost + TAT hit).

## Watch-outs
- **Thresholds are assay-specific.** A single blended coverage/call-rate cut across WGS + panels is
  meaningless — segment by `assay_type` (`dimensions/assay.tql`).
- **TAT denominator = resulted samples.** In-flight samples have no `result_date` and must be excluded
  (or reported separately as backlog), or TAT is understated.
- **Date anchor = `analysis_end_date`** (the data extract), not the wall clock.
