# Operate

Whether a visiting agent can carry out and write what it is allowed to. Checks `OPR-1` to `OPR-8`. Each applies to exposed items, as its "Applies when" line says. In step 2, before anything is decided, go through them against the code for the items you propose to expose, to find the changes each would need.

A person recovers from a clumsy interface by looking again, trying something else, or asking a colleague. A visiting agent retries, guesses, or reports success it did not have. These checks make the allowed actions possible to complete, to confirm, and to repeat safely.

### OPR-1 No action depends on a gesture
- Applies when: at least one screen item is exposed.
- Build: every exposed action can be done with the keyboard and with ordinary clicks on named controls. Where an action exists only as drag-and-drop, hover, a long press or drawing on a canvas, add a second way (a menu item, a form, a button) or offer the action through the API or an MCP tool.
- Check: complete each exposed flow using only the accessibility tree and keyboard or click actions on named controls.
- Evidence: the sequence of actions for each flow.
- Do not: remove the gesture. People who use it keep it.

### OPR-2 Inputs state their rules before they are broken
- Applies when: an exposed action takes input.
- Build: state required fields, formats, ranges and length limits in the form's attributes and visible hints, in the OpenAPI schema, and in the MCP tool's input schema. Use enumerations where the set of values is fixed.
- Check: from the form or schema alone, a caller can produce a valid input on the first attempt.
- Evidence: the schema or form markup for each exposed action.

### OPR-3 The result of an action can be read back
- Applies when: an exposed item's `kind` is `write` or `irreversible`.
- Build: return the resulting state of the record from the write, or its identifier and where to read it. On the screen, show the changed record, or a confirmation that names what changed and stays until dismissed.
- Check: after each exposed write, a visiting agent can confirm what changed without assuming it from the absence of an error.
- Evidence: the write and the read-back for each action.

### OPR-4 A write can be repeated safely
- Applies when: an exposed item's `kind` is `write` or `irreversible`.
- Build: make the write idempotent. Accept an idempotency key and return the first result for a repeated key, or define the action so that repeating it leaves the same state (set a value, not "add one more").
- Check: send the same write twice; one record is created, one payment is made, one message is sent.
- Evidence: both requests and the resulting state.
- Do not: rely on the caller not retrying. Agents retry after timeouts and dropped connections.

### OPR-5 Changes can be previewed and undone where possible
- Applies when: an exposed write changes many records, creates content other people see, or is `irreversible`.
- Build: offer a preview or a draft state before publishing. A preview returns what would change together with a token, and the action commits only when that token is sent back; record such an item with `confirm: agent`. Prefer a reversible form of the action: soft delete with restore, a cancel window before sending.
- Check: for each such action, there is a way to see the effect before committing or to reverse it after.
- Evidence: the preview response, or the undo performed.

### OPR-6 Progress and completion are observable
- Applies when: an exposed action takes longer than a request normally takes, or runs in the background.
- Build: return a job identifier with a status that can be queried, and name the final states. On the screen, state progress and completion in text exposed to assistive technology, not only in an animation.
- Check: a visiting agent can tell queued, running, succeeded and failed apart without waiting a fixed time.
- Evidence: the status responses across one job's life.

### OPR-7 Tools match tasks
- Applies when: at least one MCP tool is exposed.
- Build: shape each tool around one task a user would name ("refund an order"), not around one database table or one internal endpoint. Keep read tools and write tools separate. Give each parameter a type, a description and its constraints. Return what the next step needs: identifiers, the resulting state, and whether more results exist.
- Check: for each exposed flow, the task can be done with the tools as described, and no tool both reads widely and writes.
- Evidence: the tool list with descriptions, and the tool calls a visiting agent made for one task per flow.
- Do not: generate one tool per API endpoint and stop there. Many small tools cost the visiting agent attention and still leave it to work out the sequence.

### OPR-8 Limits are announced and recoverable
- Applies when: exposed items have rate limits, quotas or size limits.
- Build: document the limits. When one is reached, answer with the status that says so, when to retry, and which limit it was.
- Check: reach a limit on purpose; the response says when the caller may continue.
- Evidence: the limited response.
