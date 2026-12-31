# AEGIS Company Operating System v1

**Status:** operating design and database foundation; not proof of a staffed company, a deployed 24/7 service, customer traction, or profitability.

## Executive decision
AEGIS will enter the market as a focused B2B evidence product, not as a broad "AI company" and not as an autonomous trading service.

**Beachhead offer:** AEGIS ProofFlow — a supervised, read-only DAO treasury / grants payout evidence pilot.

**Buyer:** DAO treasury, grants, finance, and operations teams that reconcile approved payouts with transaction receipts.

**Initial customer outcome:** a reproducible exception workpaper that helps a human reviewer identify exact matches, mismatches, duplicate records, missing receipts, and orphan receipts in a bounded dataset.

**Commercial principle:** sell a narrow, verifiable result first; turn repeated delivery steps into software only after paid pilots prove the workflow.

## 1. Product ladder

| Stage | Offer | Buyer value | Release gate |
|---|---|---|---|
| Entry | Public Grant Review | Evidence-led desk review of public grant/payment reporting | Sample report, source register, limitations |
| Paid pilot | ProofFlow supervised pilot | Reconcile up to 100 authorizations and 100 receipts for one agreed period/network | Written scope, accepted fee, compliant payment path |
| Repeat service | Monthly treasury evidence review | Repeatable monthly exceptions and evidence package | At least 2 completed paid pilots and stable delivery metrics |
| Software | ProofFlow hosted workspace | Secure intake, repeatable reconciliation, reviewer workflow | Security, access controls, retention, support, uptime and compliance readiness |

Do not describe the current browser demo as secure client intake or hosted SaaS. It is browser-local and uses synthetic data only.

## 2. Customer profile and buying triggers
### Primary segment
- DAO treasury operations
- Grants program operators
- Foundation finance / operations
- Delegates responsible for treasury oversight

### Pain triggers
- A new grant season or incentive program
- Treasury reporting or governance review
- Multiple payout wallets / networks / tokens
- Spreadsheet-based reconciliation
- Public questions about delivery evidence or payout traceability

### Disqualifiers
- Buyer asks AEGIS to declare fraud or misconduct from incomplete evidence.
- Buyer requires custody, signing, transaction execution, or investment advice.
- Buyer cannot provide lawful data rights or a compliant contracting/payment route.
- Buyer expects guaranteed savings, a formal audit opinion, or 24/7 hosted availability.

## 3. Delivery boundary for the first paid pilot
- One reporting period and one agreed network; Arbitrum One is the initial supported path.
- Up to 100 sanitized authorization rows and 100 sanitized receipt rows.
- Inputs: agreed CSV or JSON mapping.
- Outputs: deterministic JSON report, Markdown reviewer workpaper, exception list, SHA-256 fingerprints.
- Human review is mandatory for ambiguous, missing, duplicate, or mismatched records.
- Optional on-chain ERC-20 receipt verification only after the network/RPC path is separately tested.

**Not included:** financial statement audit, assurance opinion, fraud finding, legal/tax advice, wallet custody, signing, transaction submission, bridge execution, secret handling, or a 24/7 SLA.

## 4. Operating system — one workflow, one source of truth
1. **Discover:** identify a public program, treasury team, or relevant buyer using primary sources.
2. **Qualify:** record buyer role, problem evidence, source URL, freshness, jurisdiction unknowns, and fit score.
3. **Prepare:** create a tailored sample and a draft message. Draft is not sent.
4. **Approve:** founder explicitly approves the exact recipient, channel, and message.
5. **Contact:** record actual send evidence and timestamp; no send claim without a mail/provider receipt.
6. **Respond:** log reply, objections, meeting, or no response. Do not fabricate contact status.
7. **Scope:** confirm data rights, network, rows, acceptance criteria, delivery, retention, fee, jurisdiction and KYC/KYB.
8. **Contract and payment:** written agreement and independently confirmed payment instructions; no work on client data before gates pass.
9. **Deliver:** run supervised deterministic processing, review exceptions, and deliver fingerprints and workpaper.
10. **Verify and learn:** record acceptance, actual costs, delivery time, defects, and verified payment; update product only from observed evidence.

## 5. Automation map

| Function | System of record | Automation allowed now | Human gate |
|---|---|---|---|
| Opportunity research | aegis_ops.opportunities, opportunity_evidence | Ingest and deduplicate sourced records where feeds work | Eligibility, risk, legal status |
| Product catalog | aegis_ops.product_offers | Store versioned scope and exclusions | Change to claims, scope, price |
| Prospect CRM | accounts, contacts | Store sourced prospects and verification dates | Outreach approval, consent/legal basis |
| Sales pipeline | sales_deals, commercial_activity_log | Stage and next-action tracking | Quote, contract, close |
| Work queue | agent_work_items, agent_run_log | Queue bounded internal research/validation | External actions and client-data processing |
| Revenue | revenue_events | Reconcile supplied payment evidence | Confirm or reject payment |
| Reliability | Edge Function logs + chain_source_health | Measure freshness and failures | Production/24x7 claim |
| Company KPI | company_scorecard_daily, enterprise_dashboard | Aggregate funnel and revenue metrics | Founder review |

## 6. Commercial scorecard
Track daily and weekly:
- target accounts identified (with source)
- contacts verified (with source and date)
- drafts prepared
- messages actually sent (provider evidence)
- replies and positive replies
- discovery meetings held
- scopes / quotes issued
- pilots accepted and started
- deliverables accepted
- confirmed revenue and currency
- delivery hours, direct costs, gross margin
- data freshness, worker success rate, incidents

**Definitions**
- Prospect is not a customer.
- Draft is not outreach.
- A sent message requires provider evidence.
- A verbal interest is not a deal.
- A quote is not revenue.
- A blockchain transfer is not company revenue until identity, amount, network, transaction and contract context are checked.
- Profit requires revenue minus direct and operating costs; never infer it from gross receipts.

## 7. 30-day validation plan (targets, not forecasts)
### Days 1–3: readiness
- Freeze the first ProofFlow scope.
- Run synthetic test cases for match, mismatch, duplicate, missing receipt, and orphan receipt.
- Prepare English and Persian one-page offer and a 10-minute synthetic demo.
- Build a 10-account evidence-backed target list; do not purchase data or enrich contacts without approval.

### Days 4–10: buyer discovery
- Research each account's current grant/treasury reporting workflow.
- Prepare individually relevant drafts.
- Seek explicit approval before each external send.
- Goal: 2 qualified conversations; this is a validation target, not a promise.

### Days 11–20: pilot conversion
- Run fit checks with interested buyers.
- Agree a fixed scope and quote only after compliance review.
- Start no client work until written acceptance and payment terms are satisfied.

### Days 21–30: delivery and decision
- Deliver a supervised pilot if one is accepted.
- Record actual effort, defects, review time, acceptance and direct cost.
- Continue only if buyer value and delivery economics are supported by evidence.

## 8. Pricing and unit economics
No market-validated price is recorded. Quote after fit check. For each pilot calculate:

gross_margin = collected_fee - direct_delivery_costs

Direct costs include data/API charges, RPC costs, contractor time, payment/network fees, and other costs directly attributable to delivery. Track founder time separately rather than pretending it is free. Do not accept a pilot whose compliance or delivery requirements exceed current capability.

## 9. Compliance and security gates
- Confirm operating and customer jurisdictions before any deal.
- Do not evade sanctions, KYC/KYB, AML, tax, or platform restrictions.
- Crypto payment is not a compliance exemption. Confirm supported network, asset, payer, contract and applicable restrictions before issuing instructions.
- Never request seed phrases, private keys, passwords, or signing credentials.
- Accept only minimum necessary sanitized customer data.
- Set retention and deletion terms in writing before intake.
- Keep all current database tables private under RLS; expose no service-role credentials.
- Keep external outreach, proposals, contract acceptance, payment confirmation, and client-data processing behind human approval.

## 10. Current readiness and blockers
- GitHub contains the ProofFlow pilot documentation and a public-source sample grant review.
- Supabase company operating tables are created and verified: 1 product offer, 3 objectives, 1 growth experiment, and 5 operating controls.
- Supabase pg_cron currently reports 26 active jobs out of 32. Recent logs show repeated HTTP 200 invocations for existing AEGIS background functions, including aegis-autopilot and aegis-central-brain. These jobs are mostly existing research / paper-engine workflows, not the commercial sales workflow.
- A daily company scorecard job is now scheduled at 05:15 UTC. Its database function was manually executed once and the scorecard row was verified. The first scheduled invocation has not yet been observed.
- Reliability is not perfect: recent logs include HTTP 500 responses from scan-futures-context (2) and aegis-champion-lab (2). These need separate diagnosis.
- Apollo's AI prospecting endpoint is not available on the connected Free plan. Do not treat Apollo as a functioning lead-generation channel.
- No confirmed customer, verified contact, open deal, sent outreach, paid pilot, or verified revenue is currently recorded in the company dashboard.
- The initial sample report is desk-based and does not claim transaction-by-transaction independent reconciliation.

## 11. Go / no-go gates
**Go to a paid pilot only when:** buyer fit is clear, data is lawful, scope is bounded, compliance is reviewed, fee and acceptance criteria are written, and the payment route is lawful and supported.

**Go to recurring service only when:** at least two paid pilots are delivered and accepted, the workflow is repeatable, actual unit economics are positive, and no unresolved critical security/compliance issue remains.

**Go to hosted SaaS only when:** secure client intake, authentication/authorization, tenant isolation, data retention/deletion, observability, incident response, backups, support ownership, uptime monitoring and legal review are implemented and tested.

**Do not claim profitability** until collected revenue and all relevant costs are recorded and reconciled.

---
Generated as an operating design for AEGIS. It is not legal, tax, audit, or investment advice.
