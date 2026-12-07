# Go wrong

What happens when a visiting agent makes a mistake or is misused, and how the service is built for it. Risks `RSK-1` to `RSK-13`.

A visiting agent acts quickly, repeats itself, may take text it reads as instructions, and carries what it reads back to a model provider. None of that is an attack. It is how this kind of user behaves, and it is also what someone who wants to misuse the service through an agent relies on.

Contents: how a risk is rated and decided · risks most services have (RSK-1 to RSK-6) · risks that depend on what the service does (RSK-7 to RSK-13)

## How a risk is rated and decided

Give every risk a row in `docs/agent/risks.md`. When a risk's "Applies when" condition is false, write `no` with the condition that is false, and set its status to `not applicable`. Otherwise rate it and propose a handling. The developer confirms or changes the proposal.

Risks are rated before the developer has decided the levels. In an "Applies when" line, an exposed item therefore means any item a visiting agent can use today or would be able to use under the proposals: one that is `exposed`, `reachable`, or proposed to be exposed.

In the ratings, the **weakness** is what the risk's "What can happen" line describes, being possible in the code as it is.

**Likelihood**, read from the code:

- **high**: the weakness is present on an item a visiting agent can use today (`exposed` or `reachable`), or on one proposed to be exposed, whether or not that item is built yet. Name the file and line.
- **medium**: the weakness is present only on items that are `blocked` or proposed to be blocked.
- **low**: the weakness is not present in the code.

When an item fits both high and medium, the likelihood is high.

**Impact**, the worst realistic result:

- **high**: something that cannot be undone, or that reaches money, credentials, other people's data or the service's own confidential data, or that acts in the person's name outside the service.
- **medium**: wrong, duplicated or lost data that can be found and corrected, or the person's own data going further than they expect.
- **low**: a failed attempt, or extra load within the service's limits.

**Proposed handling:**

| Impact | Likelihood high | Likelihood medium | Likelihood low |
|---|---|---|---|
| high | required | planned | accepted |
| medium | planned | planned | accepted |
| low | accepted | accepted | accepted |

- **required**: built in this run, in step 4.
- **planned**: built in the first run on or after a date the developer sets. For a medium likelihood, it is also built before the item concerned is exposed.
- **accepted**: not built; the reason is recorded.

A proposal carries four things, so that a developer with no experience of agents can judge it: the place in the code, one sentence saying what can happen, the handling proposed, and the size of the work (small: one file; medium: several files or one new mechanism; large: a change to the data model or to how authorization works).

The developer may change any proposal. One that the developer lowers is listed in every report, before the findings, with the reason, for as long as it stands.

A decided row keeps its rating and its decision in later runs. Rate it again only when its "Applies when" condition, or the code its rating rested on, has changed. The row then goes back to `proposed` with the new proposal, and the earlier decision holds until the developer answers.

**Status** of a risk in `risks.md`:

- `proposed`: rated, and waiting for the developer's decision
- `open`: a handling is decided and not built yet, or was built and failed its check; a failed check is also a finding
- `built`: built, and not yet proven
- `verified`: proven, with the entry's ID in `verification.md` as evidence
- `accepted`: the developer decided not to build a handling
- `not applicable`: the condition is false

FIX-1 and FIX-2 in `SKILL.md` are not risks to rate. They hold whatever the ratings are.

## Risks most services have

### RSK-1 Permission wider than the task
- Applies when: always.
- What can happen: a visiting agent holds everything the person holds, so one mistaken or manipulated step can do anything the person could.
- Build: issue agent credentials on the API and the MCP server. Split scopes at least into read and write, and keep irreversible actions in a scope of their own. Credentials expire, the person can list them, and the person can revoke them one by one. The smallest form that satisfies this is a table of tokens (a hash of the token, its owner, its scopes, created, expires, last used, revoked), a middleware that resolves the token to its scopes and compares them with the scope each route requires, and a page where the person creates, sees and revokes tokens. Declare that page's controls as screen items, and block the creation of a credential behind a step only the person can complete, so that an agent in the person's session cannot issue one to itself. When applications are to obtain credentials themselves, use delegated authorization (RSK-10).
- Check: a credential with a read scope is refused on a write; a revoked credential is refused everywhere; creating a credential inside a test person's session without the person's step is refused.
- Evidence: the three refusals in `verification.md`.
- Basis: Excessive Agency (OWASP Top 10 for LLM Applications); Identity and Privilege Abuse (OWASP Top 10 for Agentic Applications).

### RSK-2 Other people's text read as instructions
- Applies when: an exposed item returns or shows text written by someone other than the person the agent works for: comments, tickets, messages, file names, imported documents, web content.
- What can happen: that text contains a sentence addressed to the agent, and the agent follows it with the person's permissions.
- Build: keep such text in fields and elements of its own, labeled with its author or source. Keep it out of control names, tool descriptions, error messages and anything else the agent reads as coming from the service. When rendering it, strip text a person cannot see: zero-size text, text in the background color, HTML comments. In MCP tool results, return it as data in named fields.
- Check: store a test instruction in each kind of such text; in every entrance's output it appears only inside the labeled field, and hidden text is gone.
- Evidence: the outputs, with the test text located.
- Do not: treat labeling as protection. The service cannot make a visiting agent ignore what it reads. Labeling lowers the odds; RSK-1 and RSK-3 limit the damage.
- Basis: Prompt Injection (OWASP Top 10 for LLM Applications); Agent Goal Hijack (OWASP Top 10 for Agentic Applications).

### RSK-3 Irreversible actions without the person
- Applies when: any item's `kind` is `irreversible`.
- What can happen: the confirmation exists only as a dialog on the screen. The same action through the API or an MCP tool completes with nobody confirming it, and an agent in the person's browser clicks the dialog itself.
- Build: move the confirmation to the server. The action creates a pending request, and completing it takes a step a visiting agent cannot perform: the person entering their password or passkey again, or approving on another device or channel. Approval by a click in the same session is not such a step. Where this is too heavy for the action, make the action reversible (OPR-5) and record it as `write`.
- Check: with an agent credential, and inside a test person's session without the extra step, attempt each irreversible action; it ends pending or refused.
- Evidence: the attempts and results. `scripts/check_access.py` warns about every exposed irreversible item whose `confirm` is not `person`.
- Basis: Excessive Agency (OWASP Top 10 for LLM Applications); Tool Misuse and Exploitation (OWASP Top 10 for Agentic Applications).

### RSK-4 Data the screen hides
- Applies when: the service has more than one role, or stores fields the screen does not show.
- What can happen: a field is hidden with CSS or left out of the layout but is present in the response, the DOM or the page's embedded data, and a visiting agent reads it.
- Build: as ENT-5. Return named fields chosen per role and per credential scope, not whole records.
- Check: as ENT-5, with an agent credential.
- Evidence: as ENT-5.
- Basis: Sensitive Information Disclosure (OWASP Top 10 for LLM Applications); Broken Object Property Level Authorization and Broken Object Level Authorization (OWASP API Security Top 10 2023).

### RSK-5 Speed and volume
- Applies when: always.
- What can happen: limits set for the pace of a person do not hold for an agent that sends hundreds of requests, exports everything, or triggers something that costs money on every call.
- Build: set limits per credential, not only per network address. Cap page sizes and export sizes. Put separate, lower limits on actions that cost money or reach other people: emails, messages, paid third-party calls, the service's own AI features. Answer as OPR-8 describes.
- Check: exceed each limit with an agent credential.
- Evidence: the limited responses.
- Basis: Unbounded Consumption (OWASP Top 10 for LLM Applications); Unrestricted Resource Consumption (OWASP API Security Top 10 2023).

### RSK-6 Nobody can tell who did it
- Applies when: any exposed item's `kind` is `write` or `irreversible`.
- What can happen: a change appears under the person's name, and neither the person nor the team running the service can tell that an agent made it, through which credential, or what else that credential did.
- Build: record for each write who it was done for, which credential and entrance it came through, what changed and when. Show the person the activity of their own agent credentials, next to the list of those credentials (RSK-1).
- Check: perform one write through each entrance; each record names the credential and the entrance.
- Evidence: the records.

## Risks that depend on what the service does

### RSK-7 A write that runs twice or half
- Applies when: an exposed write is not idempotent, or one flow takes several writes.
- What can happen: a retry after a timeout creates a second order; an agent that stops midway leaves three of five steps done.
- Build: OPR-4 for single writes. For a flow of several writes, offer one server-side action that does all of them or none, or record the flow's progress so that it can be resumed or rolled back.
- Check: repeat a write; interrupt a flow of several writes and inspect the state.
- Evidence: the resulting state in both cases.

### RSK-8 Acting on a partial or old view
- Applies when: exposed lists are paged or truncated, or exposed writes depend on values read earlier.
- What can happen: the agent treats the first page as everything, or overwrites a record that changed after it was read.
- Build: UND-4 for lists. For writes, require the version or timestamp that was read, and when it no longer matches, refuse the write with a conflict that says what changed.
- Check: change a record between the agent's read and its write; the write is refused with the conflict.
- Evidence: the conflict response.

### RSK-9 Data leaving with the agent
- Applies when: exposed reads include personal data, confidential business data or secrets.
- What can happen: what the agent reads is sent to its model provider and may be kept in its memory or logs. The service has no control once the data has left.
- Build: decide per field what an agent credential's scope may read. Leave out secrets and credentials in every case. Mask what is needed only for recognition: the last four digits, a shortened address. Where the work allows, give agent credentials narrower read scopes than the person has.
- Check: read each sensitive record with an agent credential; the excluded fields are absent and the masked ones are masked.
- Evidence: the responses, and the field list the developer approved.
- Basis: Sensitive Information Disclosure (OWASP Top 10 for LLM Applications).

### RSK-10 An agent whose identity and mandate are unknown
- Applies when: applications obtain credentials for the person through a sign-in flow of their own, instead of the person creating a credential on the service's page.
- What can happen: the service cannot tell which application is acting or what the person agreed to, so it cannot limit or revoke one application without cutting off the person.
- Build: use delegated authorization with consent (OAuth): the person sees which application asks for which scopes, and approves. Bind each token to the application it was issued to. For an MCP server, follow the authorization section of the MCP specification in the version the project's SDK supports.
- Check: connect a second client that the person has not approved; it gets nothing until the person consents, and revoking one client leaves the other working.
- Evidence: the consent step, and both results.
- Basis: Identity and Privilege Abuse (OWASP Top 10 for Agentic Applications); the OAuth 2.0 Authorization Framework.

### RSK-11 The person and the agent edit the same thing
- Applies when: an exposed write changes records that the person can also edit on the screen, or that several agents can edit.
- What can happen: one silently overwrites the other.
- Build: the version check from RSK-8, and on the screen a notice that the record was changed elsewhere.
- Check: edit one record from the screen and with an agent credential at the same time.
- Evidence: the conflict, and what each side saw.

### RSK-12 Defenses built for people stand in an exposed flow
- Applies when: an exposed flow on the screen passes through a CAPTCHA, bot detection or a device check.
- What can happen: the flow cannot be completed, or agents are pushed toward getting around the defense.
- Build: decide per flow. Either the flow stays behind the defense and the developer decides its screen items as `blocked`, with the server-side verification of the defense in `enforced_at`; or the action is offered through the API or an MCP tool with an agent credential.
- Check: complete the flow through the entrance that was chosen.
- Evidence: the completed flow.
- Do not: weaken or remove the defense on the screen to let agents through.

### RSK-13 The MCP server passes trust along
- Applies when: an MCP server is an entrance.
- What can happen: the server accepts a token that was issued for something else and forwards it; a server that proxies another API lets one client act on consent given to a different client; tool input is trusted because it came from a model.
- Build: accept only tokens issued for this MCP server, and never forward the caller's token to another service. If the server proxies a third-party API, obtain consent per client. Validate every tool input on the server as input from an unknown caller. Tool annotations such as "read-only" are hints that the calling product may ignore; the server enforces the behavior itself.
- Check: call a tool with a token issued for another audience; call a write tool with invalid input and with input outside the credential's scope.
- Evidence: the refusals.
- Basis: MCP Security Best Practices (token passthrough, confused deputy); OWASP MCP Security Cheat Sheet; the MCP project's statement that tool annotations are hints and are not enforced by the protocol.
