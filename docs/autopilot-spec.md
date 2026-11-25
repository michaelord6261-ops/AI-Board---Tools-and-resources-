# Mazlan Autopilot Adoption Agent: Spec and Tracking Schema

Nov 25, 2026 · @Michael Ord

## Purpose and scope

Autopilot detects where each account sits on the maturity ladder, picks the next golden action most likely to drive repeat usage, and delivers it to the right person or the right adoption manager. IQMP is the first product; the same model extends to other Mazlan products once the golden-action tagging exists.

- **Goal:** move accounts up the maturity ladder faster, and keep them there through repeat usage.
- **Inputs:** golden-action telemetry (user and account level), role and plan data, Gainsight and PX state, certification status.
- **Outputs:** in-product prompts, emails and nudges to users; scored alerts with context to CSMs and adoption managers.
- **Out of scope for v1:** autonomous actions on customer data, pricing or commercial recommendations, products other than IQMP.

## Maturity model

Five stages, each with measurable entry criteria computed at account level in the warehouse. Thresholds below are starting hypotheses to be replaced by what the retention analysis shows.

| Stage | Entry criteria (starting hypothesis) | Autopilot's job | ADAPT stage |
| --- | --- | --- | --- |
| Try | Account provisioned, 1+ user logged in | Get the first golden action done | To map |
| Activate | 1+ activation-tier action by 2+ users within 14 days | Convert one-off use into a second use | To map |
| Habit | Same habit-tier action in 2+ distinct weeks within 4 weeks | Widen to more agents and users | To map |
| Expand | 3+ agents used, 5+ active users, 2+ roles | Spread to new teams and use cases | To map |
| Embed | Maturity-tier actions in a workflow, sustained 8+ weeks | Protect and showcase; advocacy, renewal and expansion signals | To map |

Track time-in-stage and median time-to-activate weekly. These are the headline numbers for whether Autopilot is speeding adoption up.

Open point: align stage names and exit criteria with the ADAPT definitions used in the trial playbook before build.

## Golden action tiers

Every golden action carries one tier, and Autopilot only recommends actions that have passed validation.

| Tier | What it signals | Example pattern | Used for |
| --- | --- | --- | --- |
| Activation | First value delivered | First agent run that produces a saved or exported output | Try to Activate |
| Habit | Value delivered repeatedly | Same agent skill used in 2+ distinct weeks | Activate to Habit |
| Maturity | Depth, breadth, embedding | Multiple agents chained in one workflow; second team onboarded; champion certified | Habit to Expand to Embed |

**Validation rule:** a tag stays only if accounts that perform it show materially higher 8-week retention or trial conversion than those that don't (target 2x or better lift, with enough accounts to be meaningful). Re-test quarterly and retire tags that stop predicting.

**Aha thresholds:** for each activation action, bucket accounts by count in the first 7 and 14 days, chart retention per bucket, and set the threshold at the lowest count that captures most of the lift. Test breadth (users, agents per account) alongside volume, and confirm with a holdout because power users inflate correlation.

## Recommendation engine

Build in three layers so each one is useful on its own and the log from the first trains the next.

1. **Rules (v1):** next-best action from validated paths. If accounts that did A then B retained, and this account has A but not B, recommend B. Ships fast and is easy to explain to CSMs.
2. **Sequence mining (v2):** mine the paths of accounts that reached Habit and Expand, then recommend the next step on the most common successful path for that stage, role and product.
3. **Ranking (v3):** score each candidate by expected lift x ease x role relevance, with a cold-start fallback from role and product when an account has little history.

**Guardrails (all versions)**

- Never recommend an action already completed in the last 30 days.
- 14-day cooldown after a dismissal of the same recommendation.
- Cap at 2 recommendations per user per week and 1 per account-level alert per week.
- Recommendations go to the role that can act: end user for a skill, champion for rollout, admin for provisioning.
- Every recommendation records the rule or model version that produced it, so results stay attributable.

**Channel choice:** Autopilot picks the channel by stage and urgency: in-product prompt (PX) for the next skill, email for certification or value reviews, a human alert when the account needs judgement.

## Alert triggers and routing

Alerts fire on a combination of signals, never on a single event, and always carry context: account, who did what, stage, score breakdown and a suggested next step.

| Trigger | Signal combination | Route | Tier |
| --- | --- | --- | --- |
| Stalled in stage | No stage progress past the expected time-in-stage, with some usage in the last 14 days | Adoption manager | Warm (daily digest) |
| Champion going quiet | Top user's weekly golden actions down 50%+ for 3 weeks | CSM | Hot (real time) |
| Repeat usage dropping | Repeat-usage rate down materially week on week, account in Habit or above | CSM | Hot |
| Ready to expand | Entered Expand, 5+ active users, new team or role appearing | AE or account manager | Warm |
| New user at key account | New active user in a strategic account (e.g. Elevate) | Adoption manager | Warm |
| Trial at risk | Trial day 10+ with no activation-tier action | Trial owner | Hot |
| Embed milestone | Reached Embed, sustained 8+ weeks | CSM, advocacy programme | Cold (nurture) |

**Routing rules**

- Deduplicate by account, with a cooling-off period per trigger type.
- Cap alerts per person per day, so volume never outruns attention.
- SLA for hot alerts: first action within 1 business day.
- Every alert has a one-click "not useful" option, reviewed monthly; triggers that don't produce outcomes are retired.

## Measuring Autopilot

A holdout group is non-negotiable: without accounts that receive no recommendations, you can't show Autopilot causes adoption rather than merely coinciding with it.

| Metric | Definition | Why it matters |
| --- | --- | --- |
| Recommendation acceptance | Recommendations acted on or opened / delivered | Relevance of what Autopilot suggests |
| Completion | Recommended golden action performed within 7 days | Whether guidance changes behaviour |
| Repeat-use lift | Recommended action repeated in a second week within 30 days | The real target: habit, not one-off use |
| Stage velocity | Median time-to-activate and time-in-stage, treated vs holdout | Speed of maturity |
| Alert usefulness | Share of alerts marked not useful; share leading to a logged action | Trust from CSMs and adoption managers |
| Downstream outcome | Trial conversion, retention, expansion, renewal, treated vs holdout | Commercial proof |

**Design:** randomise at account level (start with a 10 to 20% holdout), keep it fixed for at least one full trial or adoption cycle, and report lift with confidence intervals. Account-level assignment avoids contamination between users at the same customer.

**Validation of the signal itself:** track the false-negative rate, meaning the share of retained or converted accounts that were never flagged by Autopilot's stage and alert logic.

## Tracking schema

One definition of every event and stage, computed in the warehouse and pushed to PX and Gainsight. Event names are illustrative and must be reconciled with the existing golden-action and agent telemetry model before instrumentation.

### Event conventions

- Object-action naming in Title Case, e.g. `Agent Run Completed`, `User Invited`, `Certification Passed`.
- Server-side where possible; client-side only for UI interactions. One owner per event.
- 30 to 60 events in total. Only tagged golden actions feed Autopilot logic.

### Core event properties (on every golden action)

| Property | Type | Notes |
| --- | --- | --- |
| user_id, account_id | string | Account is the unit for stages and alerts |
| product | string | IQMP first |
| agent, skill | string | Which Mazlan agent and skill |
| golden_action_id | string | Key into the golden-action registry |
| tier | enum | activation, habit, maturity |
| user_role | string | From identify traits |
| outcome | enum | completed, saved, exported, abandoned |
| source | enum | organic, recommended, certification, onboarding |
| recommendation_id | string, nullable | Links the action to the recommendation that prompted it |
| timestamp | datetime | UTC |

### Identify and group traits

- **User:** role, department, seniority, certification level, first_seen, champion flag.
- **Account:** plan, product set, ICP fit tier, region, trial or paid status, strategic-programme flag, CSM and adoption manager owner, holdout flag.

### Warehouse tables

| Table | Grain | Purpose |
| --- | --- | --- |
| golden_action_registry | One row per golden action | Definition, tier, validation status, lift, last validated date |
| account_activity_daily | Account x day | Counts of golden actions by tier, agent and user |
| account_stage_history | Account x stage change | Stage, entry date, criteria met; drives time-in-stage |
| recommendations | One row per recommendation | Rule or model version, target, channel, status, dismissed or acted, timestamps |
| alerts | One row per alert | Trigger, route, tier, owner, SLA, outcome, not-useful flag |
| experiment_assignment | Account | Treated or holdout, assignment date, cohort |

### Data flow

Product telemetry (Segment or RudderStack) feeds the warehouse. dbt or SQL models compute activity, stages, recommendations and alerts. Reverse ETL pushes stage, score and next-best action to PX and Gainsight, and alerts to CRM, Teams or Slack. Every delivery and response writes back to the recommendations and alerts tables, which is the training and evaluation log.

## Build sequence and open decisions

1. **Instrument:** finalise the golden-action registry and event schema; confirm every action carries user, account, agent and skill.
2. **Baseline:** 8 to 12 weeks of data to run the aha and retention analysis; validate or retire each tag.
3. **Stages and rules (v1):** compute stages in the warehouse; ship rules-based recommendations and the first three alert triggers, with a holdout from day one.
4. **Learn:** read lift after one full adoption cycle; add sequence mining (v2) and ranking (v3) only where the log shows rules are leaving value behind.
5. **Extend:** replicate for the next Mazlan product once the IQMP loop is proven.

**Open decisions**

- [ ] Segment or RudderStack as the collection layer, and where the PQL-style scoring is computed
- [ ] Final stage names and exit criteria, aligned with ADAPT
- [ ] Thresholds for each stage, to be set from the retention analysis rather than the hypotheses above
- [ ] Holdout size, and whether strategic accounts are excluded from it
- [ ] Who owns each alert type, and the SLA for each
- [ ] Whether Autopilot sends user-facing messages directly or only through PX and Gainsight
