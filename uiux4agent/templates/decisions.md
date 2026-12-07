# Agent access: decisions

Service: example-shop · Last updated: 2026-12-07

Every decision that is not an item's level (`access.json`) or a risk's handling (`risks.md`): which entrances the service offers, and each change that people or other programs would notice. The coding agent fills every column; "Decision" and "Decided by, on" record the developer's answer. The rows below are a worked example; replace them with the project's own.

- Kind: `entrance`, `visible change` (something a person can see is added or changed) or `contract change` (what the API or a tool accepts or returns changes).
- Needed by: the check, risk, item or flow that needs it.
- Breaks an existing client: `yes` with the client, or `no` with the reason.
- Proposed: your recommendation. `yes`: make the change. `no`: the question is the developer's to answer and you advise against the change, with the reason in "What".
- Decision: `approved` or `rejected`; empty while the developer has not answered.
- Status: `proposed` (waiting for the developer), `open` (approved and not built yet), `built` or `rejected`.

| ID | Kind | What | Needed by | Breaks an existing client | Proposed | Decision | Decided by, on | Status |
|---|---|---|---|---|---|---|---|---|
| D-01 | entrance | Offer the API entrance: issue agent credentials for the endpoints under `/api`. A credential reaches only the endpoints declared as exposed (`undeclared: blocked`). | RSK-1 | no: the service issued no keys before, and the session cookie keeps working | yes | approved | A. Morgan, 2026-12-03 | built |
| D-02 | entrance | Keep the MCP server (`mcp/server.ts`) as an entrance. It accepts agent credentials issued for it, and no longer the customer's session token. | FL-01, FL-02, RSK-13 | yes: agent products that connected with a session token connect again with a credential from `/settings/tokens` | yes | approved | A. Morgan, 2026-12-03 | built |
| D-03 | visible change | A new page `/settings/tokens`, where the customer creates, sees and revokes agent credentials. | RSK-1 | no | yes | approved | A. Morgan, 2026-12-03 | built |
| D-04 | contract change | `POST /api/orders/:id/refund` answers 202 with a pending refund instead of 200 with a completed one, and requires an `Idempotency-Key` header. | RSK-3, RSK-7 | yes: the shop's web client, updated in the same change | yes | approved | A. Morgan, 2026-12-03 | built |
| D-05 | visible change | After "Refund", a new page `/refunds/:id/confirm` asks for the password. It replaces the "Refund this order?" dialog. | RSK-3 | no | yes | approved | A. Morgan, 2026-12-03 | built |
| D-06 | visible change | Deleting the account asks for the password again. | FIX-1 for A-009 | no | yes | approved | A. Morgan, 2026-12-03 | built |
| D-07 | contract change | `GET /api/orders` and `GET /api/orders/:id` return named fields and no longer `cost_price`. | RSK-4, ENT-5 | no: no client reads the field (searched `web/`) | yes | approved | A. Morgan, 2026-12-03 | built |
| D-08 | contract change | `GET /api/orders` and `list_orders` return `total` and `next_cursor`. | UND-4, RSK-8 | no: the fields are added | yes | approved | A. Morgan, 2026-12-03 | open |
| D-09 | visible change | A line above the order list that states how many of the total are shown. | UND-4 | no | yes | | | proposed |
| D-10 | visible change | An invalid address shows its error next to the field until it is corrected, instead of a notice that disappears. | UND-6 | no | yes | | | proposed |
| D-11 | contract change | The order description no longer contains the seller's note. The note is returned as `seller_note`, with its author. | RSK-2 | yes: the shop's web client shows the description; updated in the same change | yes | approved | A. Morgan, 2026-12-03 | open |
| D-12 | contract change | `PATCH /api/orders/:id/address` and `update_shipping_address` require the order's `version`, and answer with a conflict when it has changed. | RSK-11 | yes: the shop's web client, updated in the same change | yes | approved | A. Morgan, 2026-12-03 | open |
| D-13 | visible change | A notice on the order page when its address was changed elsewhere. | RSK-11 | no | yes | approved | A. Morgan, 2026-12-03 | open |
| D-14 | visible change | The tokens page lists what each credential did. | RSK-6 | no | yes | approved | A. Morgan, 2026-12-03 | open |
| D-15 | contract change | For agent credentials, `GET /api/orders` and `list_orders` return the phone number masked to its last four digits. | RSK-9 | no: the field stays | yes | rejected | A. Morgan, 2026-12-03 | rejected |
| D-16 | contract change | Serve the changed responses (D-04, D-07) under a new `/api/v2` and keep the old ones under `/api`. Advised against: the shop's web client is the only client and is updated in the same change. | D-04, D-07 | no | no | rejected | A. Morgan, 2026-12-03 | rejected |
