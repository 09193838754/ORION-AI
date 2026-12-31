# AEGIS Command Center — Implementation Status (2026-12-31)

## Implemented in Supabase

Project: `ubhvpgkufsbwxjcwwhar`

### Read-only executive views
- `aegis_ops.storage_pressure_dashboard`
  - Live database size and configured warning threshold.
  - Current pressure classification.
  - Top 10 largest relations by total size.
- `aegis_ops.executive_command_center`
  - Storage pressure.
  - Cron job counts and most recent execution timestamp.
  - Failed scheduled runs in the last 24 hours.
  - CRM counts, latest company scorecard, and approval-gated work count.

Both views use `security_invoker = true`; access is revoked from public, anon, and authenticated roles and granted to service_role.

### Storage incident workflow
- Added `aegis_ops.raise_storage_pressure_alert()`.
- Scheduled `aegis-storage-pressure-watch-every-6h` at minute 13 every six hours.
- The function only creates an approval-gated reliability work item when the database is at or above the configured 1.1 GiB warning threshold and no open storage-overage task exists.
- It does not delete, truncate, archive, vacuum, change retention, or purchase a paid plan.
- An initial urgent task was inserted and verified:
  - `15abace0-ef2c-4b4e-b1e4-a81f8d2494da`
  - Status: queued
  - Priority: 100
  - Human approval required: true

## Observed storage state at implementation

- Database measured at approximately 1,487 MB and classified `CRITICAL_OVER_LIMIT`.
- Largest relations:
  - `public.aegis_onchain_events`: 845 MB; 1,166,488 rows; all sampled rows had `amount_usd IS NULL`, and all had `raw IS NOT NULL`.
  - `public.market_candles`: 333 MB; 546,147 rows; oldest candle 2026-07-24.
  - `public.aegis_market_state_history`: 94 MB; 269,438 rows; oldest candle 2026-07-25.
  - `public.aegis_multiverse_snapshots`: 43 MB.
  - `public.aegis_multiverse_trades`: 41 MB.
  - `public.futures_funding_history`: 35 MB.
  - `cron.job_run_details`: 25 MB.
- The public-chain poller cron job remains disabled. It was not re-enabled because the database is already above the warning threshold and the on-chain event table is the largest consumer.
- No production rows were deleted and no retention policy was changed.

## Reliability and business state

- 32 existing cron jobs were observed, 26 active and 6 disabled before adding the storage watcher.
- The system-health watchdog was active at the time of inspection.
- CRM snapshot: 3 prospect accounts, 0 verified contacts, 0 deals, 0 sent outreach, 0 paid pilots, 0 confirmed revenue.
- The daily Gmail assistant automation is enabled; its latest recorded run completed on 2026-12-31. Its next scheduled run is 2027-01-01 at 09:00 Asia/Tehran.
- Gitcoin support replied with the public governance forum URL and advised reviewing discussions to choose a suitable space. This is routing guidance only, not a partnership, customer, or commercial acceptance.

## Founder approval boundaries

The AI deputy may inspect, analyze, prepare drafts, create internal approval-gated work, and verify results. It must not send external outreach, delete production data, change retention, re-enable data ingestion, spend money, change access, or make binding commercial commitments without a separate explicit approval.

## Current blockers

1. Storage is above the configured 1.1 GiB warning threshold.
2. A reversible archive/retention plan must be prepared and approved before any data removal.
3. Public-chain ingestion must remain paused until storage headroom and data quality are addressed.
4. No verified buyer contact, deal, pilot, or revenue is currently recorded.

## Verification query

```sql
select * from aegis_ops.executive_command_center;
select * from aegis_ops.storage_pressure_dashboard;
```
