# AEGIS ProofFlow — Commercial Launch System v1

**Document status:** internal launch plan / hypothesis. No customer, contract, pricing validation, or revenue is claimed.
**Product status:** early-stage read-only MVP; local browser demo and operator-run workflow, not hosted SaaS or 24/7 monitoring.

## 1. The commercial wedge

Sell a bounded evidence-reconciliation outcome, not an "AI platform".

**Offer:** ProofFlow Evidence Pack — reconcile a single DAO/grants payout batch from approved authorization records to supplied transaction receipts, then produce a reviewable exception register and reproducible evidence package.

**Buyer roles:** grants operations lead, treasury operations lead, finance controller, governance program manager, foundation operations.

**Pain hypothesis:** public transaction visibility does not itself connect a payment to its governance authorization, budget line, milestone, and acceptance evidence. The buyer needs an exception-focused workpaper, not another generic dashboard.

**Differentiation:** narrow, deterministic authorization-to-receipt traceability; transparent exceptions; source provenance; input fingerprints; human review. Do not compete as a full DAO accounting provider, audit firm, custody provider, or treasury management platform.

## 2. Package and delivery boundary

### Entry — Public Evidence Snapshot
- One publicly documented grant/payment program and one reporting period.
- Up to 20 public cases, subject to accessible primary sources.
- Deliver: source register, evidence map, exception/gap list, concise Markdown report.
- No private data, wallet connection, formal assurance, or claim of fraud.

### Paid pilot — ProofFlow Reconciliation
- One agreed network and reporting period.
- Up to 100 sanitized authorization rows and 100 sanitized receipt rows.
- Inputs: agreed CSV/JSON; no credentials or private keys.
- Outputs: report.json, report.md, exception CSV/JSON, SHA-256 manifest.
- Deterministic statuses: MATCH, MISMATCH, DUPLICATE, MISSING_RECEIPT, ORPHAN_RECEIPT, NEEDS_REVIEW.
- Optional ERC-20 receipt verification is a separate, explicitly scoped check and does not prove authorization.
- Human reviewer signs off ambiguous cases.

### Exclusions
No audit opinion, legal/accounting/tax advice, fraud determination, custody, signing, transaction submission, wallet access, client-data upload portal, uptime SLA, or 24/7 monitoring.

## 3. Commercial pricing experiment — not yet validated

Do not publish a fixed price as an established market rate. Test two written quote hypotheses only after discovery:
- Small public-evidence snapshot: fixed-scope complimentary sample only when it is low effort and based entirely on public data; otherwise quote separately.
- Paid pilot: test a fixed fee in the USD 500–1,500 equivalent range only if lawful contracting/payment is available and the buyer confirms value. This is a hypothesis, not a market benchmark or promise.

Record quoted amount, buyer reaction, objections, scope changes, direct delivery cost, founder hours, payment/network fees, and collected amount. Calculate:
- contribution = collected fee - direct delivery costs
- effective hourly return = contribution / founder delivery hours
Never count a quote, token transfer screenshot, or verbal interest as revenue. Verify payer, asset, chain, transaction, amount, contractual context, and applicable compliance before recognizing revenue.

## 4. Initial target-account hypotheses (not customers)

1. **Arbitrum Foundation / Arbitrum grants and security-program operations.** Public grants page shows active programs including the Arbitrum Security Program and Stablecoin Growth Program; verify current operational owner and vendor route before outreach.
2. **Uniswap Council / DUNI governance operations.** Public governance materials describe treasury allocations, vendor payroll/accountability, and program reporting; verify current procurement route and avoid assuming the previous season's structure remains current.
3. **DAO grant operators with milestone-based disbursement programs.** Qualify only where public records show a recurring approval-to-payout workflow and a named operational owner.

For each account, record primary-source URL, date checked, exact program, specific evidence of pain, likely owner role, vendor/procurement route, jurisdiction unknowns, disqualifiers, and a tailored value hypothesis. An organization name is not a verified contact. Do not scrape personal data or infer email addresses.

## 5. Sales workflow

1. Build a list of 10 organizations with a specific, current grant/treasury reporting trigger.
2. For each, prepare a one-page public-source sample using only public information; mark unknowns.
3. Find a role-based public contact or official vendor/procurement channel; verify from the organization's own site.
4. Prepare an individualized message draft. No message is sent without founder approval of exact recipient and body.
5. Log provider send evidence, reply, objections, meeting, and next action.
6. Before quoting: confirm buyer, problem, data rights, scope, acceptance criteria, jurisdiction, procurement, payment route, data handling, and timeline.
7. Start paid work only after written acceptance and compliant payment/contract conditions.
8. Deliver, obtain acceptance, reconcile payment, and calculate actual contribution margin.
9. Convert to recurring service only after at least two accepted paid pilots and positive observed unit economics.

## 6. 14-day validation experiment (targets, not forecasts)

- Days 1–2: test the current demo and Python package on synthetic cases; document any gaps. No external customer data.
- Days 3–4: produce two polished public-source samples with explicit evidence limits.
- Days 5–7: build 10 evidence-backed target accounts and 5 role-based contact routes.
- Days 8–10: prepare personalized outreach drafts; obtain approval before sending.
- Days 11–14: seek discovery calls, record objections, revise scope and pricing hypothesis.
- Success signal: at least 2 qualified buyer conversations and 1 written request for scope/quote. This is an experiment threshold, not an expected outcome.
- Stop/pivot if no relevant buyer pain is confirmed after 10 qualified account reviews, or if compliance/payment constraints make delivery infeasible.

## 7. Competitive positioning

DAO accounting and treasury firms already offer broad reconciliation, reporting, grants registers, and governance-ready financials. AEGIS should not claim to replace them. Position ProofFlow as a focused evidence-preparation component that can support an internal reviewer or an existing accountant, with transparent exceptions and reproducible input fingerprints. Validate willingness to buy before expanding features.

## 8. Go / no-go controls

**Go to outreach:** source-backed organization, role-based contact route, tailored draft, no restricted/sensitive data.
**Go to quote:** confirmed pain, buyer authority, scope, delivery feasibility, jurisdiction and compliance review.
**Go to client data:** written agreement, lawful data rights, secure transfer/retention plan, minimum necessary sanitized data.
**Go to delivery:** accepted scope and payment terms; no private keys or wallet credentials.
**Go to recurring service:** two or more accepted paid pilots, stable quality, positive measured contribution, documented support and retention process.
**Go to hosted SaaS:** authentication, tenant isolation, secure intake, encryption/key management, deletion/retention, monitoring, incident response, backups/restore, legal review, and support readiness independently tested.

## 9. Current blockers and truth ledger

- The repository contains an early MVP and browser-local demo; this is not hosted SaaS.
- The demo is not a secure client intake portal; use synthetic data for public demonstration.
- Automated research coverage is partial, not all chains or all opportunities.
- Supabase storage is over the configured threshold; the public-chain poller remains disabled pending storage/data-quality remediation.
- A recent on-chain ingest snapshot contained 1,166,488 rows with amount_usd null and no distinct token_address values; do not use that dataset for commercial evidence until fixed and revalidated.
- No full encrypted off-site database dump or restore test is verified.
- No customer, verified contact, sent outreach, paid pilot, confirmed revenue, or profit is currently verified.
- Jurisdiction and compliant payment route must be assessed before any transaction or contract. Crypto payment does not bypass sanctions, KYC/KYB, AML, tax, or other applicable requirements.

## 10. Weekly executive dashboard

Track: sourced target accounts; verified role-based contact routes; tailored drafts; approved sends; provider-confirmed sends; replies; qualified conversations; scopes requested; quotes issued; pilots accepted; deliverables accepted; verified collected revenue by asset/network; direct costs; founder hours; contribution margin; defects; rework; data freshness; security/compliance blockers.

**Rule:** report only evidence-backed states. Prospects are not customers; drafts are not outreach; quotes are not revenue; gross receipts are not profit.


## 11. Dated public evidence register (checked 2026-12-31)

- Arbitrum Foundation grants directory: https://arbitrum.foundation/grants — currently labels the Stablecoin Growth Program, Security Program, Dune Credit Program, and ArbiFuel as active; the former Arbitrum DAO Grant Program is marked inactive/program complete. This supports researching current program operators, not assuming they need or will buy ProofFlow.
- Uniswap Council Season 4 operational report: https://gov.uniswap.org/t/uniswap-council-uc-season-4-report/26064 — describes operational coordination, incentive programs, and treasury-related administration. It is historical evidence of a relevant workflow, not confirmation of current procurement or an active buying need.
- Basislane DAO/foundation services: https://basislane.com/daos-foundations/ — markets monthly/quarterly DAO treasury reporting, multisig reconciliation, grant registers, and related services, with a published DAO reporting price from $2,000/month. This is a competitor's advertised offer, not an independently verified transaction or a validated price for AEGIS.
- Uniswap governance overview: https://developers.uniswap.org/docs/ecosystem/governance/overview — documents governance authority over treasury spending and other decisions; use official current process documentation when tailoring a proposal.



## 12. The AEGIS Signal-to-Cash Evidence Loop (the integrated operating mechanism)

This is the proposed company-level differentiator: connect the existing OmniScan research engine, ProofFlow evidence engine, CRM, and revenue ledger into one measurable loop. It is an operating design, not a claim that the full automation is already deployed.

1. **Signal intake (OmniScan):** collect public grant calls, procurement notices, governance proposals, audit contests, ecosystem program updates, and relevant public treasury reporting. Preserve source URL, observed date, status, deadline, and raw evidence.
2. **Two-lane classification:** classify each signal as (A) an opportunity AEGIS may apply for, or (B) a prospective buyer/problem signal for ProofFlow. Never mix grant eligibility with customer intent.
3. **Evidence qualification:** score source quality, freshness, buyer/problem fit, delivery feasibility, legal/geographic eligibility, and cost. Reject stale, closed, unverifiable, or compliance-infeasible records.
4. **Proof artifact:** where only public information is needed, produce a small sample evidence map that demonstrates the buyer's problem without exposing private data or alleging misconduct.
5. **Human-approved conversion:** prepare an individualized draft and scope. The founder approves the exact recipient, content, fee, and commitments before any external action.
6. **Delivery and acceptance:** run the bounded deterministic ProofFlow workflow on agreed sanitized inputs, have a human review exceptions, and record customer acceptance.
7. **Revenue evidence:** reconcile the actual payment against the written agreement and record asset, network, transaction, payer, amount, fees, and timestamp. Only then recognize collected revenue.
8. **Learning loop:** measure reply rate, conversion, delivery time, defects, rework, direct cost, and contribution margin. Stop features and segments that do not improve buyer outcomes or economics.

### Why this is stronger than a generic AI dashboard

- It links every sales claim to a source and every delivery result to reproducible evidence.
- It uses one product to solve one expensive, bounded operational pain before attempting broad SaaS.
- It separates public intelligence, buyer qualification, client delivery, and verified cash collection.
- It makes profitability measurable rather than inferred from activity or token balances.

### Operating rule

No stage advances merely because an AI agent generated text. Each transition requires its defined evidence: source record, verified buyer role, approved message, written scope, accepted deliverable, or confirmed payment. AI can prepare and check; the founder retains authority over consequential external actions.


## 13. Expanded target-account hypotheses (public evidence checked 2026-12-31)

These are account-level research leads, not verified buyer intent, contacts, or procurement opportunities. Rank them by workflow relevance and current evidence; do not send generic bulk outreach.

| Account / program operator | Public workflow evidence | ProofFlow fit hypothesis | Qualification / risk |
|---|---|---|---|
| Arbitrum Foundation — Security Program / Stablecoin Growth Program | Official grants directory marks both programs active. https://arbitrum.foundation/grants | Potential need for milestone, incentive, or program evidence workpapers. | Medium fit; no evidence of an open vendor procurement or stated reconciliation pain. Verify program operator and vendor route. |
| Uniswap Council / DUNI governance operations | Season 4 report describes operational coordination, incentive programs, and treasury administration. https://gov.uniswap.org/t/uniswap-council-uc-season-4-report/26064 | Potential need to tie approved governance activity to downstream payments and milestone evidence. | Medium fit; report is historical and procurement structure may have changed. Re-qualify current owner. |
| Rocket Pool Grants Management Committee (GMC) | Official Round 44 grant/bounty/retrospective application threads show a live governance cycle with a January 7, 2027 deadline. https://dao.rocketpool.net/t/round-44-gmc-call-for-grant-applications-deadline-is-january-7/4216 | Potential need for milestone evidence and payout records across recurring grant rounds. | Medium-low fit; no buyer pain or vendor budget confirmed. Do not confuse their grant application deadline with a sales deadline. |
| Lido Ecosystem Grants Organization (LEGO) | Lido governance proposal describes direct support to security initiatives and milestone-by-milestone releases. https://research.lido.fi/t/lego-grant-proposal-fixing-shared-problems-before-they-turn-into-lost-funds/12159 | Strong workflow adjacency: grant selection, backers, milestones, public Safes, and staged payouts. | Medium fit; public discussion does not establish an unmet need or procurement path. Existing internal tooling may already cover some functions. |
| TheDAO Security Fund / ETHSecurity Initiatives | The Lido proposal describes funding thresholds, co-funding, public initiative pages, and milestone-linked payouts. https://initiatives.thedao.fund/ | Potential need for reproducible milestone/payment evidence across multiple initiatives. | Medium fit; verify current scope and operator. Do not imply an endorsement or relationship. |
| Livepeer Network Engineering SPE | Forum describes retroactive grants requiring proof of existing adoption/impact, plus direct grants and public treasury categories. https://forum.livepeer.org/categories | Potential need for evidence packages tying deliverables and adoption to grant outcomes. | Medium-low fit; the track is aimed at contributors, not necessarily a buyer of third-party services. |

### Prioritization rule

First research the operator, not every grant applicant. Prioritize accounts with recurring multi-recipient payouts, milestone-based releases, public evidence expectations, and a discoverable official vendor route. Before outreach, find a current role-based contact from the account's own website/forum and document why the contact is relevant. If no official route or buyer authority can be verified, keep the account in research-only status.



## 14. Live qualification refresh — 2026-12-31

### Priority adjustments from current primary sources

1. **Optimism Foundation — highest research priority, not qualified.** The June 25, 2026 dissolution proposal states that remaining milestone monitoring would move to the Foundation through a third-party contractor agreement after the Grants Council and Milestones and Metrics Council were dissolved. This is a credible vendor-workflow trigger, but not an RFP, open budget, or invitation. Route: identify the Foundation's current official procurement/vendor channel and whether a contractor scope is still active. Source: https://gov.optimism.io/t/council-dissolution-proposal-dissolve-the-milestones-and-metrics-council/10733
2. **Arbitrum Foundation — medium research priority.** Its official grants page currently lists active Stablecoin Growth, Security, Dune Credit, and ArbiFuel programs, but these programs do not themselves prove demand for payout reconciliation. Qualify a specific program operator and operational pain before pitching. Source: https://arbitrum.foundation/grants
3. **Lido LEGO / Lido Governance — medium-low research priority.** A January 2026 governance discussion explicitly raises the balance between privacy in payroll/grant payouts and retaining an accountability signal. This is adjacent to ProofFlow but the discussion proposes a ZK privacy layer, which AEGIS does not currently implement. Do not claim that ProofFlow solves ZK privacy. Source: https://research.lido.fi/t/enhancing-privacy-implementing-zk-commitments-for-lido-payroll-grants/11145
4. **Uniswap Council — low-to-medium research priority.** Season 5 renewal material describes a shift away from the previous intermediary disbursement model and toward predefined budgets / DUNI-associated execution. This may reduce the old reconciliation use case; any pitch must be framed as an independent evidence-preparation add-on, not as replacing the Council's existing accounting. Source: https://gov.uniswap.org/t/uniswap-council-uc-season-5-renewal/26065
5. **Rocket Pool GMC — excluded from automated grant/application lane.** The current Round 44 thread explicitly says applications must be submitted by genuine applicants and not by an AI agent or automated system. AEGIS must not submit or automate an application there. Source: https://dao.rocketpool.net/t/round-44-gmc-call-for-grant-applications-deadline-is-january-7/4216

### Current CRM treatment

Optimism Foundation and Lido LEGO / Lido Governance have been added to the private aegis_ops.accounts prospect register as identified, with compliance not_reviewed; neither has a verified contact or deal. Existing Arbitrum DAO, Arbitrum Foundation, and Uniswap Council records remain prospects, not customers. No outbound contact has been made in this refresh.

### Next qualification gates

- Optimism Foundation: verify the current contractor arrangement is active and locate an official vendor/procurement route.
- Arbitrum Foundation: identify a program operations owner and validate a specific reconciliation gap.
- Lido: determine whether the accountability issue remains open and whether a non-ZK evidence workpaper would help.
- Uniswap: confirm Season 5 operating model and whether any external reconciliation work is actually purchased.
- If no current buyer or official route is verifiable, keep the account in identified/research-only state.


## 15. Contact-route preparation — 2026-12-31

- Optimism's official Get in Touch page lists hello@optimism.com for partnership and product introductions: https://optimism.com/get-in-touch/ . This is a general contact route, not a verified procurement inbox.
- An unsent Gmail draft was prepared asking to be routed to the correct team to determine whether a bounded ProofFlow evidence-workpaper pilot is relevant. The draft makes no claim that an active procurement need exists and includes the public repository URL. It is not sent pending founder approval.
- Arbitrum's official contact page provides a web contact form; no form was submitted. https://arbitrum.io/contact
- Lido's official LEGO process directs contributors to contact a relevant LEGO member via Telegram; no individual was messaged. https://lido.fi/lego
- No verified named decision-maker, procurement invitation, quote request, or buyer commitment has been established.
