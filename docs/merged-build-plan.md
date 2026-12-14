# Merged build plan: Mazlan adoption brain + Autopilot

Status: draft for approval. No code written. Supersedes the standalone nine-phase plan from the Autopilot thread.

Sources: `docs/autopilot-spec.md` (Autopilot spec) and the "Mazlan adoption brain: Claude Code build kit" artifact (infrastructure, `CLAUDE.md`, phases 0 to 6).

## Decision
Autopilot is **Phase 5 of the adoption brain kit**, not a separate project. The build uses the kit's repo (`mazlan-adoption-brain` monorepo), warehouse schema (`adoption`), dbt for models, and n8n for pipelines. Python is used only for scoring, validation analysis and tests.

## What the architecture board adds
Source: the "Mazlan adoption brain: architecture and priority actions" whiteboard. Facts below are the board's, not verified here.

- **Layers:** 0 People (contact record), 1 Facts (warehouse), 2 Evidence (SharePoint and call extracts), 3 Know-how canon. One team plugin reads all four and powers Autopilot, MBRs/trial reviews/LAMPs, and content. The Adoption Hub (internal knowledgebase) is fed from the plugin; MVP live 4 to 15 January.
- **Person fluency stages (content):** 1 Starter, 2 Explorer, 3 Practitioner, 4 Builder, 5 Multiplier. Stages 1 to 3 are measured; 4 and 5 are confirmed by a Champion or adoption manager. The account stage (Try to Embed) drives alerts; the person's stage drives content.
- **Starting thresholds (proposal, to live in config):** Starter to Explorer: 3+ active days in 30 plus a level 1 action. Explorer to Practitioner: 12+ active days plus level 2 actions. Practitioner to Builder: 18+ active days plus a level 3 action in regular use. Builder: level 4 actions with prompts reused by 5+ users in 2+ teams.
- **Two-axis engine:** depth (highest golden-action level completed, 1 to 5, tagged by Product) by frequency (active days in 30). Depth sets the level; daily use lifts it by one, capped at 5. Four quadrants: light and occasional, daily but shallow, deep but occasional, deep and daily. Every recommendation records which axis it moves.
- **IQMP golden actions by level (draft, for Product to confirm):** the 17 levelled IDs and 2 trust events are now seeded in `warehouse/registry/golden_actions.yaml`. Board claim: Search is 83% of IQMP Mazlan turns (591 of 712, four weeks to 31 Oct, 25 accounts), so most users sit at level 1.
- **Six content tags:** audience, fluency stage, account stage, product, persona, golden action. Autopilot never serves untagged content.
- **Six-week plan:** week 1 name layer owners and get InfoSec sign-off; week 2 tagging live; week 4 calls extracted; week 6 plugin shipped and Autopilot pilot on 25 accounts.

## Where each Autopilot phase lands

| Autopilot phase (old) | Now lives in | Notes |
|---|---|---|
| 1 Registry and tracking plan | Kit Phase 2 (warehouse), `golden_action_registry` | Seed from `context/iqmp-golden-actions.xlsx` first. The PM intake sheet only fills gaps. Add the tracking plan under `warehouse/` or `docs/`, plus the schema validator in CI. |
| 2 Warehouse models | Kit Phase 2 | Add `account_activity_daily`, `account_stage_history`, `recommendations`, `alerts`, `experiment_assignment` to the kit's list. Synthetic seeds and dbt tests. |
| 3 Stage engine | Kit Phase 5 (scoring) | Two ladders, see conflicts below. Thresholds in dbt seeds, not code. |
| 4 Validation analysis | Kit Phase 5 | Python script under `scripts/` or `analysis/`, run on synthetic data first. Needs real events (`gold_process`). |
| 5 Recommender v1 | Kit Phase 5 (`recommendations`) | Rules as config. Output to the table only; a human approves sends. |
| 6 Alert engine | Kit Phase 5 | Triggers, tiers, dedupe, caps, "not useful" field. |
| 7 Delivery adapters | Kit Phase 3 (n8n) and Phase 6 | Dry-run first. Real PX, Gainsight, Teams or Slack only behind flags. |
| 8 Experiment and measurement | Kit Phase 5 and 6 | Holdout defined before anything sends (kit 1.6). |
| 9 Hardening | Kit Phase 6 | Pilot of 25 accounts, go-live checklist, runbooks. |

Decision gates are kept: one stop after each Autopilot piece, as before.

## Kept from the Autopilot thread
- Dry-run by default; no writes to Gainsight, PX, CRM, Teams or Slack unless enabled per environment.
- Every recommendation and alert records rule or model version, inputs and outcome.
- Config over constants; synthetic data and IDs only in fixtures and logs.
- Do not push or open PRs unless asked (overrides the kit's "PR per phase" default).

## Taken from the kit
- Repo layout: `plugin/`, `canon/`, `warehouse/`, `pipelines/`, `hub/`, `scripts/`, `tests/`, `docs/`.
- Domain rules: account stages Try, Activate, Habit, Expand, Embed; ADAPT retired; person fluency stages Starter to Multiplier; six content tags.
- Guardrails: never overwrite opt-out flags, exclude non-person and shared accounts, work against `-dev` only.
- `docs/decisions.md` as the log for every assumption and open item.

## Conflicts to resolve (logged in `docs/decisions.md`)
1. **Two ladders, one word.** The spec's stages are account-level (Try to Embed); the kit also scores people (Starter to Multiplier) and writes `person_stage_history`. Autopilot needs both tables and distinct names in code.
2. **Tier vs depth level.** Spec tiers (activation, habit, maturity) vs the kit's depth levels 1 to 5. Needs an explicit mapping per action.
3. **Stage rule.** The spec uses entry criteria; the kit proposes depth sets the stage and daily use lifts it by one, capped at 5, with stages 4 and 5 needing confirmation. Both are proposals; thresholds are config.
4. **Name.** Autopilot vs Adoptimus Prime.
5. **Table overlap.** Both define `golden_action_registry`, `account_activity_daily`, `account_stage_history`, `recommendations`, `alerts` and `experiment_assignment`; the kit's field lists win where it has them.
6. **Regression.** Can an account drop a stage? Still open (old gate 3).

## Blocked on you
- The kit's five context files are not in this environment: skill file, contact-records brief, `iqmp-golden-actions.xlsx`, Hub sitemap. Only the spec is. Needed before the registry and stage rules.
- SQL dialect (T-SQL, Fabric or Synapse).
- The `mazlan-adoption-brain` repo: I can't create repositories here. Create it, or tell me to scaffold it in this repo and move it later.
- Real events: `gold_process` access.

## Proposed next step
Run the kit's Prompt 0 against the real context files, adding this plan as the Autopilot section, then proceed to the kit's Phase 2 with the registry and the five Autopilot models as the first deliverable.
