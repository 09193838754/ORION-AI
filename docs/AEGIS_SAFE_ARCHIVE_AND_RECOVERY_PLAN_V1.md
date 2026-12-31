# AEGIS Safe Archive & Recovery Plan v1
Date: 2026-12-31
Project: `ubhvpgkufsbwxjcwwhar`

## Executive decision

**Do not delete, truncate, detach, drop, rewrite, or change retention for any production table yet.** The current evidence does not identify a safe "old data" deletion set. The largest on-chain event table is unusually recent, not historical cold data, and market history is actively used by research workflows.

## Backup facts and limits

- The connected project is on the Free plan.
- Current Supabase documentation says Free projects should regularly export data with the Supabase CLI and maintain off-site backups; automatic daily backups are described for Pro, Team, and Enterprise.
- No backup listing/restore management action is available through the connected project tools in this session.
- **Founder selected private Google Drive as the intended off-site destination.** However, the Google Drive connector is currently unavailable in this ChatGPT workspace (listed as disabled by administrator / installation unavailable); no Drive account, private folder, or upload permission is connected or verified.
- Therefore a complete backup has **not** been created or verified in this run. Selecting Google Drive is a destination decision, not proof of access or backup completion.
- A SQL view or a copy inside the same database is not a backup and does not reduce database usage.
- GitHub repository is public; production database dumps must never be uploaded to this repository, public releases, or public workflow artifacts.

## Live evidence collected

### Largest relations

| Relation | Rows (estimate/current count where queried) | Total size | Heap | Indexes |
|---|---:|---:|---:|---:|
| public.aegis_onchain_events | 1,166,488 | 845 MB | 509 MB | 335 MB |
| public.market_candles | 546,171 | 333 MB | 126 MB | 207 MB |
| public.aegis_market_state_history | 269,438 | 94 MB | 45 MB | 49 MB |
| public.aegis_multiverse_snapshots | 24,908 | 43 MB | — | — |
| public.aegis_multiverse_trades | 74,041 | 41 MB | — | — |
| public.futures_funding_history | 67,295 | 35 MB | — | — |

### Important discovery: on-chain events are not old data

- `aegis_onchain_events` spans only 2026-12-19 06:44 UTC through 12:39 UTC in the current query (about six hours).
- It contains six chains, with BSC and Base the largest contributors.
- All 1,166,488 rows had `amount_usd IS NULL`.
- The raw JSON averages about 109–110 bytes per row; its measured aggregate size is much smaller than the full relation. The heap and indexes are the larger consumers.
- The table has a unique index on `(chain_key,event_key)`, a primary key, and time/token/wallet indexes. Do not drop these without query-plan and workload validation.
- The scheduled `aegis-public-chain-poller-every-minute` job is currently disabled. Do not re-enable it until storage and event-value quality are addressed.

### Market history is active research data

- `market_candles` contains Toobit futures 1h history across 290 symbols from July 24 through Dec 31, 2026; 15m futures data from Dec 6 through Dec 31; plus spot history.
- `aegis_market_state_history` contains 269,438 rows across 290 symbols from July 25 through Dec 31.
- Market candles show a high update counter (36m updates since stats reset) but no estimated dead tuples in the inspected snapshot; autovacuum ran recently. Investigate upsert behavior and workload before considering index maintenance.
- No time partitioning exists for these three largest relations.
- These are not safe-to-delete merely because they are older than a few days or months.

## Recommended archive architecture

### Phase A — establish a genuine off-site backup (mandatory gate)
1. Connect a private Google Drive account and designate a private folder controlled by the project owner. Verify that the folder is not link-public and that the connected identity has only the required access.
2. Use the Supabase CLI backup path documented by Supabase, with a restricted one-time credential stored only in the runner's secret store.
3. Export roles, schema, and data as separate artifacts; preserve migration history separately and document exclusions such as Vault secrets, Edge Functions, cron definitions, and Storage objects.
4. Encrypt at rest before upload; use least-privilege destination credentials; never place connection strings or tokens in source code, logs, or this public repository.
5. Generate SHA-256 checksums and a manifest containing project ref, UTC export time, Postgres version, table row counts, file sizes, and included/excluded components.
6. Confirm remote object existence, size, checksum, and access controls.
7. Restore to an isolated disposable target (never over production) and compare row counts, key constraints, RLS, functions, and critical query results.

**No production retention changes until all seven gates pass.**

### Phase B — selective cold archive
- First candidates for analysis (not automatic deletion): old raw on-chain payloads, redundant historical snapshots, and duplicate/obsolete research artifacts.
- Preserve normalized event identity and audit metadata: chain, event key, transaction hash, log index, event timestamp, wallet/token, source, and checksum.
- Archive by deterministic time windows and chain, with immutable manifests and per-batch checksums.
- Test retrieval and reconciliation from archive before considering source-row deletion.
- Keep all market candle history needed for backtests, reproducibility, and model validation unless the research owner explicitly approves a retention schedule.
- Never use "copy into another table in the same database" as a disk-reclamation strategy.

### Phase C — reclamation (separate approval required)
- Only after successful restore/retrieval validation, delete a precisely bounded batch in a maintenance window.
- Record pre/post row counts, min/max timestamps, checksums, and query-plan/latency impact.
- Use small batches; avoid long locks and avoid `VACUUM FULL` on production without a separately approved downtime plan.
- Re-measure actual database size after normal vacuum/rewrite behavior. Deleting rows alone may not immediately return disk to the provider.

## Immediate containment

- The scheduled public-chain poller remains disabled.
- Do not add new ingestion schedules while the project is over the warning threshold.
- Keep the six-hour storage-pressure alert active.
- Investigate whether any external caller can still invoke the deployed poller; cron being disabled does not prove the Edge Function is unreachable.
- Do not purchase a plan or add paid storage without explicit approval.

## Blocker

Google Drive is the selected destination, but its connector is disabled by the workspace administrator and no private folder or credential path is connected. The next step requires enabling an approved Drive integration or using a different private destination only after the founder explicitly selects it. The connected tools cannot download a complete database dump or verify an off-site restore in this session. No backup is claimed.

## Acceptance criteria

- Full export exists outside the source project.
- Checksums and manifest validate.
- Isolated restore completes.
- Row counts and critical records reconcile.
- Storage objects, cron jobs, Vault secrets, Edge Functions, and migration history have separately documented treatment.
- Only then submit a bounded retention/deletion proposal for founder approval.
