# Decisions log

Format: ID, status, decision or question, owner.

## Decided
- D1 (2026-12-14): Autopilot is Phase 5 of the Mazlan adoption brain kit. Owner: Michael Ord.
- D2 (2026-12-14): Use the kit's stack: monorepo, dbt, `adoption` schema. Python only for scoring and analysis. Owner: Michael Ord.
- D3 (2026-11-25): Tracking plan uses vendor-neutral Segment-style track, identify and group definitions. Owner: Michael Ord.
- D4 (2026-11-25): Dry-run by default; no push or PR unless asked. Owner: Michael Ord.
- D5: ADAPT is retired (kit domain rules), so the spec's "ADAPT stage: to map" column is dropped.

- D6 (2026-12-14): Work in one place. Until the `mazlan-adoption-brain` repo exists, everything lives in this repo using the kit's layout (`warehouse/`, `docs/`, `tests/`) plus an `autopilot/` Python package, so it can be moved wholesale. Owner: Michael Ord.
- D7 (2026-12-14): Registry is a YAML file in the repo (source of truth) and generates a dialect-neutral CSV seed for the warehouse `golden_action_registry` table; CI fails if the seed is stale.
- D8 (2026-12-14): Registry seeded only from the board's IQMP table. Agent, skill, tier, event name and owner stay empty (status `proposed`) until Product supplies them.

- D9 (2026-12-17): Mazlan Maturity Index runs 0 to 5. Level 0 (Not started) added for provisioned users who have never signed in, so adoption denominators are complete. Owner: Michael Ord.
- D10 (2026-12-17): Scoring is depth x frequency with two gates that only hold a level back: breadth (holds 3) and confirmation (holds 4 and 5). Definition lives in `warehouse/registry/maturity_index.yaml`, versioned semantically. Owner: Michael Ord.
- D11 (2026-12-17): v2 rule: the use case TYPE sets the level (1 Find, 2 Record, 3 Analyse, 4 Connect, 5 Multiply), so any action in any product places the same way. The level follows what the work joins, not what it is called.
- D12 (2026-12-17): Target is every active user at level 3 (Practitioner) or above.
- D13 (2026-12-17): Single name is "Mazlan Maturity Index", unit "level", so it is not confused with the account stages (Try to Embed).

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
- Q13: Is depth scored per product or across products? (board) Owner: Product.
- Q14: Who owns each layer (people, facts, evidence, canon)? (board) Owner: Michael Ord.
- Q15: Who confirms Builder and Multiplier stages? (board) Owner: Michael Ord.
- Q16: Which 25 accounts form the pilot sample? (board) Owner: Michael Ord.
- Q17: Which ID is which in the paired actions INC-01/02 and DOC-01/03, and what are the trust events X-03 and DOC-04 called? Owner: Product.
- Q18: Agent and skill for every IQMP golden action, plus the event name and owner. Needed to move any action past `proposed`. Owner: Product (PM intake sheet).
- Q19: Keep or drop the breadth gate, after the first validation run. It is the least evidenced part of the algorithm. Owner: Adoption team.
- Q20: Approve the draft AI Fluency with Mazlan level definitions, which everything in the index inherits. Owner: Adoption team.
- Q21: Treatment of users who have never signed in: level 0 (proposed) vs unstaged (contact records brief). The two answers give different adoption percentages. Owner: Adoption team.
- Q22: The Gainsight PX event for each golden feature, top five per product. Depth is inferred rather than measured until these exist. Owner: Product and Gainsight PX.
