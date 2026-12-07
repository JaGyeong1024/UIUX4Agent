# Enter

Where a visiting agent can get in, and whether each item was decided. Checks `ENT-1` to `ENT-6`.

Contents: the three entrances · what else is reachable · what a block is · proposing entrances · the declaration file · checks

## The three entrances

**Screen.** Every request made with the person's own session. The sender may be the person, or a visiting agent working in the person's browser or signed in with the person's password. Some agents read the page through the accessibility tree, some through screenshots, some through both. Find this entrance in the code as routes and pages, forms, buttons, and the requests they send. In a single-page application, the endpoints the page calls with the session cookie belong to the screen.

**API.** Every request made with an agent credential: an API key or a token issued for programs, including the keys the service already issues for integrations. The same endpoint can belong to both entrances; it is then two items, because what the session may do and what an agent credential may do are decided separately. If the service issues no such credential yet, the API entrance does not exist yet. List the endpoints under the screen, and report under RSK-1 that an agent can act only by holding the person's whole session.

An entrance you propose with `yes` in `docs/agent/decisions.md` is declared before it exists. List each item you propose to offer or to refuse through it under that entrance, undecided and with `proposed`, so that the developer decides them in the same step as everything else. The `entrances` field keeps naming only the entrances that exist today.

**MCP server.** The service's own Model Context Protocol server, which an agent product connects to and whose tools it calls. Find it as MCP server code: tools, resources, prompts, the transport, and how callers are authenticated.

## What else is reachable

Look for items that were never meant to be reached. These are the usual sources of undecided items.

- Endpoints that return more fields than the screen shows.
- Data embedded in the page for the client framework: hydration payloads, inline JSON, data attributes.
- Admin, internal, debug and health routes that rely on not being linked.
- Endpoints with no authentication, or with authentication but no check of who owns the record.
- GraphQL introspection, API documentation pages and source maps left on in production.
- Old API versions that are still served.

## What a block is

On the API and the MCP server, a block means the server refuses agent credentials for the item. Where the service already issues keys, a block, a narrower scope or `undeclared: blocked` takes something away from the clients that hold them. Propose each such narrowing as a `contract change` row in `docs/agent/decisions.md` that breaks an existing client; the developer decides it like any other.

A visiting agent that works inside the person's session looks to the server like the person. On the screen, a block is therefore real in three cases only, each enforced on the server (FIX-1):

- The route is removed from the server. The item stays in the declaration, `enforced_at` names the file the route was registered in followed by "removed", and the proof is the 404. A route can be removed on any entrance.
- The action needs a step only the person can complete: entering the password or a passkey again, or approving on another device or channel. A click in the same session is not such a step.
- The action sits behind a defense against automation that the server verifies: a CAPTCHA, bot detection or a device check (RSK-12).

Everything else on the screen is either exposed or left reachable. Record which.

A step only the person can complete serves two different decisions. The item is `blocked` when the action is not offered to visiting agents at all. It is `exposed` with `confirm: person` when a visiting agent is meant to start the action and the person completes it. The completing step is then an item of its own, and that item is `blocked`.

## Proposing entrances

Which entrances the service offers is the developer's decision. Propose from what the repository shows, and give each proposal a row in `docs/agent/decisions.md`.

| The repository shows | Propose |
|---|---|
| A screen, and endpoints that accept only the session | Prepare the screen. Propose agent credentials on the existing endpoints, so that there is an entrance where a block can be enforced, and list the `api` items you propose with it. |
| A screen and an API with keys or tokens | Prepare both. |
| An MCP server | Prepare it with the others. Its tools call the same server-side functions as the API (FIX-2). |
| No MCP server | Do not build one unasked. Give the question a row in `decisions.md`, with what the server would offer: task-shaped tools for agent products that connect over MCP. Propose `yes`, and list its items, only when the repository or the developer shows that agent products are to connect that way. Otherwise propose `no`. |

Tools that a web page registers in the browser (WebMCP) are, at the date in `references/sources.md`, a draft with experimental browser support. They run inside the person's session, so declare each one as a screen item, with the tool's name in place of the control.

## The declaration file

`docs/agent/access.json` has four fields for the whole service, a list of items and a list of flows.

| Field | Content |
|---|---|
| `service` | the service's name |
| `updated` | the date of the last edit, as YYYY-MM-DD |
| `entrances` | the entrances that exist today, from `screen`, `api`, `mcp` |
| `undeclared` | what an agent credential gets today for an endpoint or tool that is not listed: `reachable`, or `blocked` once agent credentials work from an allow-list and that is proven |

Each entry in `items`:

| Field | Content |
|---|---|
| `id` | `A-001`, `A-002`, …; never reused |
| `entrance` | `screen`, `api` or `mcp` |
| `target` | on the API, the method and path as the code writes it; on the MCP server, `tool: name`; on the screen, the page, the control and the request it sends, as in `/orders/:id → Refund button → POST /api/orders/:id/refund`. A request that no control sends is written as the request alone. A group that shares everything else may be one entry with `*` in the path. |
| `does` | one sentence: what a visiting agent reads or does here |
| `kind` | `read`, `write`, or `irreversible` (cannot be undone from inside the service: delete, pay, send, publish, grant access) |
| `level` | `reachable` while the item is undecided; afterwards the level the developer decided: `reachable`, `exposed` or `blocked` |
| `proposed` | the level you propose, while the item is undecided; empty afterwards |
| `reason` | why: your reason while undecided, the developer's once decided |
| `decided_by`, `decided_on` | the developer's name and the date; both empty while undecided |
| `enforced_at` | for `blocked`: the server file and line that refuses the visiting agent, with a word on how, or the file a removed route was registered in, followed by "removed"; empty until it is built |
| `confirm` | `none`; `agent`, when the action commits only after the caller has received a preview and sent it back (OPR-5); `person`, when it commits only after a step only the person can complete (RSK-3). Reads and blocked items use `none`. |
| `evidence` | the IDs of the entries in `verification.md` that prove the service behaves at the decided level, as a list; empty until it is proven |

Each entry in `flows`:

| Field | Content |
|---|---|
| `id` | `FL-01`, `FL-02`, … |
| `task` | the task in the words a person would use |
| `items` | the IDs of the items the task needs: exposed ones, and until the decision the ones proposed to be exposed |
| `evidence` | the IDs of the entries in which a visiting agent carried out the task |

On the first run nothing is decided: every item is `reachable` with a proposal, `undeclared` is `reachable`, and `flows` holds the tasks you propose to offer, made of the items you propose to expose.

## Checks

### ENT-1 The inventory is complete
- Applies when: always.
- Build: list routes, endpoints and tools from the code (the framework's route listing, the router files, the OpenAPI document, the MCP server's tool registration) and give each an item.
- Check: every route, endpoint and tool found in the code is an item's target, is the request in a screen item's target, or falls under an item's pattern.
- Evidence: the files or command the list came from, and the count compared with the declaration.

### ENT-2 Every item is decided
- Applies when: always.
- Build: bring undecided items to the developer together, each with a proposed level and reason.
- Check: `scripts/check_access.py` lists no undecided item.
- Evidence: the script's output.

### ENT-3 Blocks hold
- Applies when: at least one item is `blocked`.
- Build: enforce each block on the server (FIX-1) and name the place in `enforced_at`.
- Check: attempt each blocked item. On the API and the MCP server, use an agent credential. On the screen, use a test person's session: request the removed route, or attempt the action without the person's step or without passing the defense.
- Evidence: each attempt and its refusal, status and body, in `verification.md`.

### ENT-4 One gate
- Applies when: an action is offered through more than one entrance.
- Build: have the API handler and the MCP tool call the same server-side function that the screen's request reaches, behind the same authorization and validation (FIX-2).
- Check: for each such action, send through the API and the MCP tool an input that the screen's path rejects: a missing permission, an invalid value, another person's record.
- Evidence: the rejected request per entrance, and the file and line of the shared function.

### ENT-5 Hidden means absent
- Applies when: the service has more than one role, or stores fields the screen does not show (internal notes, costs, flags, other people's records).
- Build: select fields and records on the server by role and by credential scope, so that what is not shown is not sent.
- Check: compare the fields in the response, the DOM and the page's embedded data with what the screen shows that role.
- Evidence: the response for a restricted role or an agent credential, with the absent fields named.

### ENT-6 What is offered can be found
- Applies when: at least one item is `exposed` on the API or the MCP server.
- Build: describe exposed endpoints in an OpenAPI document served at a documented address, and exposed tools in the MCP server's tool list, each with what it does and what it changes. Take blocked items out of both. An undecided item that is already described there stays until it is decided. The address of the OpenAPI document is an item itself.
- Check: with only the service's address and an agent credential, list what the credential may use.
- Evidence: the document or tool list as fetched with an agent credential.
