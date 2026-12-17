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
- D14 (2026-12-17): User type is a first-class dimension of the index. Two types: Mazlan Champion and Mazlan User. Index v1.1.0. Owner: Michael Ord.
- D15 (2026-12-17): Champion status comes from the Salesforce contact record (`Contact.Mazlan_Role__c = Mazlan Champion`), not from usage. The top-5% rule is a discovery mechanism only: it proposes a Champion flag for human confirmation and never feeds scoring (`champion_discovery.feeds_scoring: false`). Defining Champions by high usage and then expecting high usage of Champions is circular, and would move people into a harder profile for doing well.
- D16 (2026-12-17): Expectation profiles, not separate formulas. The algorithm is unchanged; a profile sets only two parameters, the frequency band set and the target level. Three profiles at v1.1.0: `champion.default` (standard bands, target 4), `user.default` (standard bands, target 3), `user.occasional` (occasional bands, target 2).
- D17 (2026-12-17): The occasional band set exists because the standard set caps a genuinely occasional end user (a permit to work once a month, an occasional document read) at level 1 however well they use Mazlan. That is a measurement artefact, not low maturity, and it made reporting wrong and Autopilot's recommendations wrong in the same stroke.
- D18 (2026-12-17): Two target measures are reported side by side and neither replaces the other: `portfolio_target` (level 3 or above, the Ideagen goal) and `at_profile_target` (at or above this person's own profile target, the operational measure Autopilot works to).
- D19 (2026-12-17): Autopilot suppresses curriculum for anyone at or above their profile target. An occasional end user doing exactly what their job asks is not a problem to fix.
- D20 (2026-12-17): Reporting is filterable by user type, product, account, region and profile. `role_band` is reserved as a future profile dimension.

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
- Q23: Which products and roles sit in the `user.occasional` profile. The profile's `product` field is PENDING until the adoption team confirms the list. Owner: Adoption team and Product.
- Q24: Does the Salesforce contact record carry a Mazlan Role field today, and who maintains it? Profiles key off it, and the contact records brief records the enrichment work as not yet done. Owner: Michael Ord.
- Q25: Reconcile the stated Ideagen goal of level 3 for everyone with a profile target of level 2 for general end users. Either the goal applies to Champions and role-holders whose jobs contain Mazlan-relevant work most weeks, or a level 3 target for someone who raises a permit once a month is not a real target. Owner: Adoption team.
- Q26: Is the top-5% percentile scoped per product per account, or per product across the estate? `min_cohort` is 20, with a per-product fallback, and the two answers rank different people. Owner: Adoption team.
- Q27: Should Champions have a higher target (4) or the same target with a different band set? v1.1.0 assumes the higher target. Owner: Adoption team.
