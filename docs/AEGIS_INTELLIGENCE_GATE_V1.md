# AEGIS Intelligence Gate v1

Date: 2027-01-01
Status: Database component deployed and smoke-tested; live-source integration remains pending.

## Purpose
Introduce a fail-closed decision layer between raw observations and opportunity claims. It scores evidence quality, freshness, net economic headroom, and risk. It is designed for both blockchain opportunity research and commercial opportunity triage, but does not execute trades, move funds, or mutate source datasets.

## Database objects
- Private schema: `aegis_private`
- Decision ledger: `aegis_private.intelligence_decisions`
- Pure scorer: `aegis_private.score_opportunity(jsonb)`
- Scoring + ledger RPC: `aegis_private.evaluate_and_record_opportunity(text,text,jsonb)`

The schema is not exposed to anon/authenticated clients. Execution is granted to `service_role` only. RLS is enabled on the ledger.

## Input contract
The scorer accepts a JSON object with:
- `evidence_count`
- `verified_evidence_count`
- `age_minutes`
- `expected_value_usd`
- `estimated_cost_usd`
- `risk_score` (0-100; higher means riskier)

## Scoring
- Evidence: verified / total evidence, 30% weight.
- Freshness: 100 at <=5m, 85 at <=15m, 60 at <=60m, 25 at <=240m, otherwise 0; 20% weight.
- Economics: positive net headroom as a percentage of expected value; 25% weight.
- Risk: 100 - risk score; 25% weight.

## Decision gates
- `qualified`: at least one verified item, age <=60m, expected value > estimated cost, risk <=70, and total score >=70.
- `watch`: some evidence exists, age <=240m, and risk <=85, but qualification is not met.
- `rejected`: otherwise.

Every result includes reasons and guardrails. Live execution and source-data mutation are always false.

## Verification performed
- Strong synthetic case: score 87.50, decision `qualified`.
- Weak synthetic case: score 17.50, decision `rejected`, with missing verified evidence, stale evidence, and high-risk reasons.
- Ledger smoke test: a synthetic record was inserted and then removed; final check confirmed zero smoke-test rows remain.
- Existing Supabase project remained `ACTIVE_HEALTHY`.
- Existing core Cron jobs (market scan, signal evaluation, futures context/candles/funding, autopilot, chain poller, wallet intelligence, cold archive) were observed active at verification time.

## Important limitation
This v1 component is deployed in the database but is not yet wired into the live chain poller, ProofFlow pipeline, or central brain. No claim is made that current production opportunities are being automatically scored by it. Next step is a read-only shadow integration with explicit source adapters, followed by comparison against human-reviewed outcomes. No live execution should be connected.
