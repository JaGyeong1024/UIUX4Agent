# Agent access: report

Service: example-shop · Covers: the whole service · Mode: full run · Date: 2026-12-07

This file holds the latest report and is replaced on every run. The content below is a worked example; replace it with the project's own.

## Declaration

| Entrance | exposed | blocked | reachable, decided | undecided |
|---|---|---|---|---|
| screen | 3 | 3 | 3 | 1 |
| api | 3 | 1 | 0 | 0 |
| mcp | 2 | 0 | 0 | 0 |

`undeclared`: blocked. Flows: 5, of which 3 are verified.

## Proposals the developer lowered

| Risk | Proposed | Decided | Reason | Since |
|---|---|---|---|---|
| RSK-9 Data leaving with the agent | planned | accepted | The customer chooses to connect an agent, and the address is needed for the task. | 2026-12-03 |

## Findings

| Check or risk | Where | What a visiting agent can or cannot do | Proposed change |
|---|---|---|---|
| ENT-2 | A-011, `src/routes/orders.ts:88` | Reach `GET /api/orders/export.csv` with the customer's session, although no page uses it and nobody decided to offer it. | Block it by removing the route. Needs a decision. |
| UND-4 | `src/orders/list.ts:22`, seen in V-001 | Cannot tell whether a page of 20 orders is the whole list. | Return the total and the next cursor (D-08). It is built with the handling of RSK-8, planned for 2027-01-15. State the count above the list (D-09, needs a decision). |
| UND-6 | `web/orders/AddressForm.tsx:41`, seen in V-011 | On the screen, misses why an address was refused: the message disappears after four seconds and is not tied to the field. | Keep the error next to the field until it is corrected (D-10, needs a decision). |
| OPR-8 | `src/middleware/rate-limit.ts:3` | Is refused at the limit with no time to retry, so it retries at once. | Add the retry time to the refusal. Not built: it belongs to the handling of RSK-5, which the developer accepted on 2026-12-03. |
| RSK-2 | `src/orders/notes.ts:40` | Reads a seller's note as part of the order description. | Return the note in a field of its own (D-11). Planned for 2027-01-15. |
| RSK-6 | `src/audit/log.ts:20` | Changes an order without the log showing that a credential did it. | Record the credential and the entrance, and show them on the tokens page (D-14). Planned for 2027-01-15. |
| RSK-11 | `src/orders/address.ts:15` | Overwrites an address the customer changed a moment earlier. | Require the order's version (D-12) and show a notice on the page (D-13). Planned for 2027-01-15. |

## Results of the checks

| Check | Result | Evidence or reason |
|---|---|---|
| FIX-1 | pass | V-004, V-008 |
| FIX-2 | pass | V-003, V-009, V-011, V-012 |
| ENT-1 | pass | V-012 |
| ENT-2 | fail | `check_access.py` lists A-011 as undecided |
| ENT-3 | pass | V-004, V-008 |
| ENT-4 | pass | V-003 (API), V-009 (MCP), V-011 (screen), V-012 (the shared functions) |
| ENT-5 | pass | V-001 (API), V-005 (MCP), V-011 (screen) |
| ENT-6 | pass | V-006 (API), V-009 (MCP) |
| UND-1 | pass | V-011; it failed in V-010 and was fixed in `web/orders/OrderActions.tsx:27` |
| UND-2 | pass | V-011 |
| UND-3 | pass | V-001 (API), V-005 (MCP), V-011 (screen) |
| UND-4 | fail | V-001: no total count and no cursor. Built with RSK-8, planned for 2027-01-15. |
| UND-5 | pass | V-001 (API), V-005 (MCP), V-011 (screen) |
| UND-6 | fail | V-011: on the screen the address error disappears. The API and MCP errors pass in V-003, V-007 and V-009. |
| UND-7 | pass | V-013 |
| OPR-1 | pass | V-011; it failed in V-010 for the same reason as UND-1 |
| OPR-2 | pass | V-013 (API and MCP), V-011 (the address form) |
| OPR-3 | pass | V-002 (MCP), V-003 (API), V-011 (screen) |
| OPR-4 | pass | V-002 (MCP), V-003 (API), V-011 (screen) |
| OPR-5 | pass | V-002 (preview), V-003 and V-011 (pending until the customer confirms) |
| OPR-6 | not applicable | no exposed action runs in the background or takes longer than a request |
| OPR-7 | pass | V-002, V-005, V-009 |
| OPR-8 | fail | `src/middleware/rate-limit.ts:3`: the refusal carries no retry time. Belongs to RSK-5, accepted on 2026-12-03. |

Risks, from `risks.md`: 5 verified, 4 open, 2 accepted, 2 not applicable.

## Unverified

| What | Needed to run it |
|---|---|
| FL-04 "Refund order 1042 on the website." | A separate agent session that can drive a browser, signed in as the test customer. None was available in this run. |
| FL-05 "Change the shipping address of order 1043 on the website." | The same. |

## Decisions needed

1. A-011 `GET /api/orders/export.csv`: block it by removing the route (proposed), or leave it reachable with a reason.
2. D-09: approve a line above the order list that states how many of the total are shown, or keep the count in the response only.
3. D-10: approve showing the address error next to the field until it is corrected.
