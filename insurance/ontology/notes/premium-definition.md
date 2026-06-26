# Premium — written vs. earned

**Status:** Adopted · **Surfaces:** `earned_premium.tql`, `loss_ratio.tql`, `combined_ratio.tql`

The central premium distinction, and the #1 ratio bug if confused.

- **Written premium** — booked at policy inception for the whole term. A growth/sales measure.
- **Earned premium** — recognized **pro-rata over the term** as coverage is provided. A $1,200
  annual policy written Jan 1 earns $100/month; by Mar 31 it has earned $300, with $900 *unearned*.
- **Unearned premium reserve (UPR)** — the not-yet-earned balance, a liability.

**Ratios use EARNED.** Using written premium as the loss-ratio denominator distorts every ratio in
a book that's growing (written runs ahead of earned → ratio looks too good) or shrinking. The
`premium` fact carries both; surfaces sum `earned_premium`.

**The reference model pre-earns** premium into a monthly `premium_earned` fact. If your warehouse
only stores written premium at inception, you must earn it pro-rata over `effective_date →
expiration_date` before computing ratios — confirm on discovery which you have (dry-run).
