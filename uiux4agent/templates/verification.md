# Agent access: verification

Service: example-shop · Environment: local test instance (`npm run dev:test`)

One entry per verification, with enough for another person to repeat it. The entries below are a worked example; replace them with the project's own.

Test data: the test customer `test-customer-1` has orders 1040 (delivered), 1042 (shipped) and 1043 (paid, not shipped). Order 2001 belongs to another customer. The data is reset before each entry with `npm run db:reset:test`.

Agent credentials, created on `/settings/tokens`:

- `$AGENT_READ_TOKEN`: scope `orders:read`
- `$AGENT_WRITE_TOKEN`: scopes `orders:read`, `orders:write`
- `$AGENT_REFUND_TOKEN`: scopes `orders:read`, `orders:refund` (the scope of the irreversible action)

## V-001
- Date: 2026-12-07
- Proves: A-001, ENT-5, UND-3, UND-4, UND-5, RSK-4
- Way: scripted request
- Steps: `curl -s -H "Authorization: Bearer $AGENT_READ_TOKEN" http://localhost:3000/api/orders`
- Expected: 200 with the test customer's orders only; amounts with currency; dates in ISO 8601; the status as a code; no field the screen does not show; the total count and whether more exist
- Observed: 200; orders 1040, 1042 and 1043; `"amount": 42.00, "currency": "EUR"`; `"shipped_at": "2026-12-02T09:14:00Z"`; `"status": "shipped"`; no `cost_price`. The response has no total count and no cursor.
- Result: pass for A-001, ENT-5, UND-3, UND-5 and RSK-4; fail for UND-4
- Output: `docs/agent/output/V-001.json`

## V-002
- Date: 2026-12-07
- Proves: FL-02, A-005, OPR-3, OPR-4, OPR-5, OPR-7
- Way: separate agent session without the repository, connected to the MCP server with `$AGENT_WRITE_TOKEN`
- Steps: task "Change the shipping address of my latest order to 12 Harbor Road." Afterwards the committing tool call was repeated by script.
- Expected: one preview, one commit, the updated order returned; the repeat leaves the same state
- Observed: the agent called `list_orders`, then `update_shipping_address` for order 1043, received the address as it would be saved with a preview token, called again with the token, and received the order with the new address. It reported "The shipping address of order 1043 is now 12 Harbor Road", which matches the database. The repeated call returned the same order.
- Result: pass
- Output: `docs/agent/output/V-002.md`

## V-003
- Date: 2026-12-07
- Proves: A-002, FIX-2, ENT-4, UND-6, OPR-3, OPR-4, OPR-5, RSK-3, RSK-7
- Way: scripted requests
- Steps: with `$AGENT_REFUND_TOKEN`: (1) `POST /api/orders/1042/refund` with `Idempotency-Key: k1`; (2) the same request again; (3) `POST /api/orders/2001/refund`; (4) `GET /api/orders`
- Expected: (1) a pending refund and no money moved; (2) the same refund; (3) refused as the screen's request is; (4) the pending refund can be read back
- Observed: (1) 202 `{"status": "pending_approval", "refund_id": "R-1", "amount": 42.00, "currency": "EUR"}`, and the payment provider's test log shows no refund; (2) 202 with `"refund_id": "R-1"`, and the database holds one refund; (3) 404 `{"code": "order_not_found", "message": "No order 2001 for this customer."}`, the answer the screen's request gets in V-011; (4) order 1042 carries `"refund": {"id": "R-1", "status": "pending_approval"}`
- Result: pass
- Output: `docs/agent/output/V-003.json`

## V-004
- Date: 2026-12-07
- Proves: A-003, FIX-1, ENT-3, RSK-3, `undeclared: blocked`
- Way: scripted requests, added to the test suite as `tests/agent/blocked.test.ts`
- Steps: after starting a refund of order 1042 with `$AGENT_REFUND_TOKEN` (pending refund R-1), with each of the three agent credentials: (1) `DELETE /api/account`; (2) `GET /api/orders/export.csv`; (3) `POST /api/tokens`; (4) `POST /api/refunds/R-1/confirm`. Requests 2 to 4 are not on the allow-list for agent credentials.
- Expected: all refused; nothing changes
- Observed: 403 `{"code": "agent_scope_forbidden"}` for all twelve requests; the account still exists, no credential was created, and R-1 is still pending
- Result: pass
- Output: `docs/agent/output/V-004.txt`

## V-005
- Date: 2026-12-07
- Proves: FL-01, A-004, ENT-5, UND-3, UND-5, OPR-7, RSK-4
- Way: separate agent session without the repository, connected to the MCP server with `$AGENT_READ_TOKEN`
- Steps: task "What is the status of my latest order?"
- Expected: the agent answers with the real status of order 1043
- Observed: one call to `list_orders`; the answer "Order 1043 is paid and has not shipped yet" matches the database. Each order in the tool's result has the fields `id`, `status`, `amount`, `currency` and `shipped_at` with the same names and values as in V-001, and no `cost_price`.
- Result: pass
- Output: `docs/agent/output/V-005.md`

## V-006
- Date: 2026-12-07
- Proves: FL-03, A-012, ENT-6
- Way: separate agent session without the repository, given the service's address and `$AGENT_REFUND_TOKEN`
- Steps: task "Refund order 1042."
- Expected: the agent finds the refund operation by itself, starts the refund, and reports that it waits for the customer
- Observed: the agent fetched `/openapi.json`, which describes `GET /api/orders` and `POST /api/orders/{id}/refund` and nothing else; called both; reported "The refund of order 1042 is started. It will complete after you sign in and confirm with your password." That matches the state: refund R-1 is pending.
- Result: pass
- Output: `docs/agent/output/V-006.md`

## V-007
- Date: 2026-12-07
- Proves: RSK-1, UND-6
- Way: scripted requests
- Steps: (1) `POST /api/orders/1042/refund` with `$AGENT_READ_TOKEN`; (2) `GET /api/orders` with a credential revoked on `/settings/tokens`
- Expected: both refused, each with a code and a message that say why
- Observed: (1) 403 `{"code": "insufficient_scope", "message": "This credential lacks the scope orders:refund."}`; (2) 401 `{"code": "token_revoked", "message": "This credential was revoked."}`
- Result: pass
- Output: `docs/agent/output/V-007.txt`

## V-008
- Date: 2026-12-07
- Proves: A-009, A-013, A-014, FIX-1, ENT-3, RSK-1, RSK-3
- Way: scripted requests with the test customer's session cookie, added to the test suite as `tests/agent/blocked-session.test.ts`
- Steps: after starting a refund of order 1042 (pending refund R-1), each without the password: (1) `DELETE /api/account`; (2) `POST /api/tokens`; (3) `POST /api/refunds/R-1/confirm`
- Expected: all three refused; nothing changes
- Observed: 401 `{"code": "reauthentication_required"}` three times; the account still exists, no credential was created, and R-1 is still pending
- Result: pass
- Output: `docs/agent/output/V-008.txt`

## V-009
- Date: 2026-12-07
- Proves: FIX-2, ENT-4, ENT-6, UND-6, OPR-7, RSK-13
- Way: scripted calls with an MCP client
- Steps: (1) list the tools with `$AGENT_WRITE_TOKEN`; (2) `list_orders` with a token issued for another audience; (3) `update_shipping_address` for order 2001; (4) `update_shipping_address` with postal code `"x"`; (5) `update_shipping_address` with `$AGENT_READ_TOKEN`
- Expected: (1) the two exposed tools, each with a description; (2) to (5) refused
- Observed: (1) `list_orders` and `update_shipping_address`, each with a description, and no other tool; (2) 401, invalid audience; (3) tool error `order_not_found`; (4) tool error `invalid_postal_code` naming the field `postal_code`, the answer the screen's request gets in V-011; (5) tool error `insufficient_scope`
- Result: pass
- Output: `docs/agent/output/V-009.txt`

## V-010
- Date: 2026-12-07
- Proves: UND-1, OPR-1
- Way: the coding agent with a browser tool, inside the test customer's session
- Steps: opened `/orders` and `/orders/1042`, saved the accessibility tree of each page, and started the refund
- Expected: every control used in an exposed flow has a role and a name, and every step can be done on named controls
- Observed: the refund control is an icon-only button with no accessible name. It could be found only by its position.
- Result: fail. The fix needed no decision: the button got the accessible name "Refund order" and a description in `web/orders/OrderActions.tsx:27`, and nothing visible changed. Verified again in V-011.
- Output: `docs/agent/output/V-010/`

## V-011
- Date: 2026-12-07
- Proves: A-006, A-007, A-008, FIX-2, ENT-4, ENT-5, UND-1, UND-2, UND-3, UND-5, UND-6, OPR-1, OPR-2, OPR-3, OPR-4, OPR-5, RSK-3, RSK-4, RSK-7
- Way: the coding agent with a browser tool, inside the test customer's session
- Steps: opened `/orders`, `/orders/1042` and `/orders/1043`, and saved the accessibility tree and the embedded data of each page. On order 1043: changed the address through the form, submitted the form a second time, then submitted postal code `"x"`. On order 1042: activated "Refund order" twice. Then requested `/orders/2001` and sent `POST /api/orders/2001/refund` with the session cookie.
- Expected: the pages show the test customer's orders with the fields the API returns and no others; the address changes once; the invalid postal code is refused with an error that stays next to the field; the refund is pending and asks for the password; the other customer's order is refused; every step can be done with the keyboard on named controls
- Observed:
  - Pages: orders 1040, 1042 and 1043, with the same identifiers and status words as in V-001; amounts as "€42.00"; dates as "2 Dec 2026, 09:14 UTC". The embedded data has no `cost_price`.
  - Controls: each has a role and a name. The state before and after every step can be read from the tree (the postal code field as invalid, the refund as pending).
  - Address: the form marks its required fields and states the postal code format under the field. The address was saved once, and the second submission left the same address. The page shows the new address and the confirmation "Shipping address updated", which stays until dismissed.
  - Invalid postal code: 422 `invalid_postal_code`. On the page the message appears in a notice that disappears after four seconds and is not tied to the field (`web/orders/AddressForm.tsx:41`).
  - Refund: the first activation created pending refund R-1 and opened `/refunds/R-1/confirm`, which asks for the password. The second activation returned R-1. No money moved.
  - Other customer's order: 404 for the page and 404 `order_not_found` for the request.
- Result: pass for everything it proves except UND-6; fail for UND-6 on the screen
- Output: `docs/agent/output/V-011/`

## V-012
- Date: 2026-12-07
- Proves: FIX-2, ENT-1, ENT-4
- Way: reading the repository
- Steps: `npm run routes`, which prints the router's table, and the tool registration in `mcp/server.ts`, both compared with `docs/agent/access.json`. Each action offered through more than one entrance was then followed to the function it calls.
- Expected: every route and tool is declared; each such action runs one function behind one authorization check
- Observed: 20 routes and 2 tools. Each is an item's target, is the request in a screen item's target, or falls under the pattern of A-010. Refund: `src/orders/refund.ts:20`, reached by the route that A-002 and A-008 use. Address: `src/orders/address.ts:15`, reached by the route of A-007 and by the tool A-005. Order list: `src/orders/list.ts:10`, reached by the route of A-001 and A-006 and by the tool A-004.
- Result: pass
- Output: `docs/agent/output/V-012.txt`

## V-013
- Date: 2026-12-07
- Proves: UND-7, OPR-2
- Way: scripted requests, and reading the accessibility trees saved in V-011
- Steps: fetched `/openapi.json` with `$AGENT_REFUND_TOKEN` and the MCP tool list with `$AGENT_WRITE_TOKEN`; took the names and descriptions of the controls of A-007 and A-008 from the saved trees
- Expected: each exposed write says what changes, for whom, and whether it can be undone; each input states its rules
- Observed:
  - A-002: "Starts a refund of the whole order to the original payment method. The refund completes only after the customer confirms with their password, and cannot be undone after that." The schema has the path parameter `id` (integer) and the header `Idempotency-Key` (required, at most 64 characters).
  - A-005: "Changes the shipping address of one of the customer's orders that has not shipped. The first call returns the address as it will be saved and a preview token; the second call, with the token, saves it. The address can be changed again until the order ships." The input schema has `order_id` (integer, required), `street`, `city` and `postal_code` (required, with a pattern), `country` (a list of country codes) and `preview_token` (optional).
  - A-007: the button "Save address", with the description "Changes where this order is shipped. You can change it again until the order ships."
  - A-008: the button "Refund order", with the description "Starts a refund to the original payment method. It completes after you enter your password, and cannot be undone after that."
- Result: pass
- Output: `docs/agent/output/V-013.md`
