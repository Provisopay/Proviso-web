# Proviso: Architecture Essentials

Quick reference for coding agents. Details: `ARCHITECTURE.md` (section numbers in brackets). If they disagree, `ARCHITECTURE.md` wins.

## Product in one line
- Approved order reserves department budget → seller paid only for accepted items → remainder returns to that budget

## Repos [3]
- `proviso-contracts` → `proviso-sdk` → `proviso-api` → `proviso-web` (release order)
- Build the first two now; the other two at M3
- API and web touch contracts **only through the SDK**
- Pin exact versions; no cross-repo source imports
- Interface spec is frozen at v1; `MockOrgClient` must match it [3.1]
- One-command setup in every repo

## Stack [4]
- Contracts: Rust, `soroban-sdk`, `proptest`
- SDK, API, web: strict TypeScript
- API: Fastify, Zod, PostgreSQL, Drizzle, `pg-boss`
- Web: Next.js, React, TanStack Query, Tailwind, Stellar Wallets Kit

## Never break these
1. The contract is the authority on money. API and database are never in the money path
2. No server holds a key that can move money. The API has one sign-in challenge key only
3. One contract per organization, one token per organization
4. **No upgrade function. No pause on settlement**
5. Reserved funds leave only as payment to the seller or release to the same budget
6. Silence never triggers payment; the seller escalates instead
7. Money uses checked `i128` integers. No floats. JSON amounts are strings
8. No names, descriptions or links on-chain, only salted SHA-256 hashes
9. Money state never goes in temporary storage
10. Order terms are fixed at submission; config changes affect new orders only. Exceptions: deadline (later only), payout, receiver, arbiter
11. **No new delivery after the deadline.** Otherwise a seller can block closing forever
12. If nothing is escalated, the buyer can always close after the deadline

## Accounting [5.4]
- `allocated = available + reserved + spent`
- `custody = unallocated + Σ(available + reserved)`
- `token balance >= custody`
- Reserve: available → reserved
- Pay: reserved → spent, custody falls
- Cancel or close: unpaid reserved → available
- Refund: spent → available, custody rises

## Roles [5.2]
- Members: Admin, Finance, Requester, Approver, Receiver
- Per order, not members: Seller, Arbiter
- Same order: requester ≠ approver; receiver ≠ requester or approver; seller ≠ arbiter
- Withdrawal: Finance requests, a different Admin approves

## Order states [5.6]
- Pending → Approved → Active → Closed
- Exits: Rejected, Cancelled
- **Funds are reserved on the final approval, not at submission**
- Before seller acknowledges: buyer can cancel
- After: seller closes any time, or Finance closes after the deadline
- Finance cannot close while a delivery is unresolved

## Delivery states [5.7]
- Submitted → Final (all accepted)
- Submitted → Contestable (some or none accepted) → Final or Escalated
- Submitted → Escalated (receiver silent past window)
- Escalated → Final (arbiter rules, full claim paid, or seller drops)
- One unresolved delivery per order
- Arbiter range: already accepted ≤ final ≤ claimed; pay only the increase

## Code pattern for moving money [5.9]
- Authorize → validate → calculate → write state → transfer → emit event
- One shared `pay_accepted()` for review, resolve and `raise_acceptance`
- Recheck roles and separation at every step, not only at submission

## Limits
- 1–10 lines per order; whole quantities
- 1–3 tiers; 1–5 approvals; above the top tier fails
- Quantity and price above zero
- Inspection and contest windows: 1–30 days

## Off-chain [7]
- Only the indexer writes chain-derived tables
- Event, derived rows and cursor commit in one transaction; dedupe by event ID
- RPC event history is about 7 days by default; do not let the indexer fall behind
- Seller's reserve check reads the contract directly, not the API, and verifies code hash, token and metadata hash

## Every contribution
- Update `ROADMAP.md` in the same change, then run `python3 scripts/roadmap.py --write`

## Limits on AI and contributors
- Forbidden and locked files, packages and logic: `Constraints.md`

## Test that must always pass [9]
- Allocate 1,000 → order 10 × 50 → accept 8 → close
- Expect: available 600, reserved 0, spent 400, seller +400
- Also all 15 scenarios in `PRD.md` appendix A

## Do not add without a written decision [11]
- Upgrades, multiple tokens, prepayment, protocol fees, outside escrow, automatic payment on silence, factory contract, joint-agreement system

## Still open
- Silent-receiver rule, non-upgradeable contracts, first customer, arbiter source, tax withholding, 10-line resource cost

## Known limits, not bugs [12]
- Silent arbiter and no agreement → contested money stays locked. No timeout, on purpose
- Stolen Admin key exposes unreserved money
- Refunds are voluntary
- Live contracts cannot gain new functions
