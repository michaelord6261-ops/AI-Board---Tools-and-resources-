# Decisions log

Format: ID, status, decision or question, owner.

## Decided
- D1 (2026-12-14): Autopilot is Phase 5 of the Mazlan adoption brain kit. Owner: Michael Ord.
- D2 (2026-12-14): Use the kit's stack: monorepo, dbt, `adoption` schema. Python only for scoring and analysis. Owner: Michael Ord.
- D3 (2026-11-25): Tracking plan uses vendor-neutral Segment-style track, identify and group definitions. Owner: Michael Ord.
- D4 (2026-11-25): Dry-run by default; no push or PR unless asked. Owner: Michael Ord.
- D5: ADAPT is retired (kit domain rules), so the spec's "ADAPT stage: to map" column is dropped.

## Open
- Q1: SQL dialect (T-SQL, Fabric or Synapse). Owner: Gavin (per kit).
- Q2: Where does the code live until the `mazlan-adoption-brain` repo exists? Owner: Michael Ord.
- Q3: Account stage vs person stage: confirm both tables and naming. Owner: Michael Ord.
- Q4: Mapping from spec tiers (activation, habit, maturity) to kit depth levels 1 to 5. Owner: Product, per product.
- Q5: Stage rule: entry criteria (spec) vs depth plus frequency (kit). Owner: Michael Ord.
- Q6: Can an account regress a stage? Owner: Michael Ord.
- Q7: Autopilot or Adoptimus Prime as the name. Owner: Michael Ord.
- Q8: Collection layer vendor (Segment, RudderStack or PX only). Owner: Michael Ord.
- Q9: Holdout size, and whether strategic accounts are excluded. Owner: Michael Ord.
- Q10: Alert owners and SLAs per trigger. Owner: Michael Ord.
- Q11: Does Autopilot message users directly or only via PX and Gainsight? Owner: Michael Ord.
- Q12: `gold_process` access and the kit's missing context files. Owner: Michael Ord.
