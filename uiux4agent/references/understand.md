# Understand

Whether a visiting agent can read the screen and the data in the same context as the person. Checks `UND-1` to `UND-7`. Each applies to exposed items, as its "Applies when" line says. In step 2, before anything is decided, go through them against the code for the items you propose to expose, to find the changes each would need.

A person reads a screen with everything around a value: its label, its unit, its color, its place in a table, what was there a minute ago. A visiting agent gets the accessibility tree, a screenshot or a JSON response, and loses whatever is carried only by layout, color or convention. These checks put that context into the page and the response themselves. They leave the screen's design as it is. Where a check adds text a person can see, or changes a response, the change is a row in `docs/agent/decisions.md` that the developer approves before it is built ("What this skill changes" in `SKILL.md`).

Most of the screen checks are also accessibility requirements. If the project already tests against WCAG 2.2, reuse those results as evidence for UND-1 and UND-2.

### UND-1 Controls have a name and a role
- Applies when: at least one screen item is exposed.
- Build: use native elements (`button`, `a`, `input`, `select`, `table`) or give custom controls a role and an accessible name. Icon-only buttons get a text label for assistive technology. Each form field is tied to its label.
- Check: in the browser's accessibility tree, every control used in an exposed flow has a role and a name that says what it does. No two different controls on one page share a name.
- Evidence: the accessibility tree of each page an exposed flow passes through, saved to a file.
- Do not: add `aria-label` text addressed to agents ("AI: click here"). The name is the same one a screen-reader user hears.

### UND-2 State is stated
- Applies when: at least one screen item is exposed.
- Build: put status in text, and expose selected, expanded, disabled, checked, invalid, busy and current-page through the matching attributes. A status shown by a colored dot also has its word.
- Check: for each exposed flow, the state before and after each step can be read from the accessibility tree alone.
- Evidence: the tree before and after one state change per flow.

### UND-3 Values carry their meaning
- Applies when: at least one item is exposed.
- Build: on the screen and in responses, give a value its unit, currency, time zone and the time it was current. Use ISO 8601 for dates in responses. Send enumerations as stable codes with a documented list, not as display text that changes with language.
- Check: pick the values a person acts on in each exposed flow; for each, the unit, the reference it is compared against, and its age can be read from the same place as the value.
- Evidence: the list of those values with where each attribute is found.

### UND-4 A partial view says it is partial
- Applies when: an exposed list, table or search result is paged, truncated or limited.
- Build: return the total count and whether more exist, with the cursor or page to continue. On the screen, state "showing 50 of 1,240" in text. State active filters and sort order in the page and echo them in the response.
- Check: from one page of results, a visiting agent can tell that it does not have everything and how to get the rest.
- Evidence: one truncated response and the matching screen text.

### UND-5 One thing has one name and one identifier
- Applies when: items are exposed on more than one entrance, or an exposed flow refers to one record on several pages.
- Build: show or expose each record's identifier, and use the same identifier and the same field names on the screen, in the API and in MCP tools. A status called "On hold" on the screen is not `paused` in the API and `suspended` in a tool.
- Check: take one record through every entrance offered; its identifier and the names of its fields match.
- Evidence: the same record as each entrance returns it.

### UND-6 Errors say what, why and what next
- Applies when: at least one item is exposed.
- Build: an error states what failed, why, and what the caller can do. In responses it carries a stable code, a message and the field it concerns. On the screen it stays visible next to its cause until it is resolved, and is announced to assistive technology.
- Check: trigger the common failures of each exposed flow (missing field, invalid value, no permission, conflict, limit reached); each can be told apart and acted on from the error alone.
- Evidence: the response or accessibility-tree excerpt for each failure.
- Do not: return a success status with an error inside the body, or show the error only in a message that disappears after a few seconds.

### UND-7 What an action will do is stated before it is taken
- Applies when: an exposed item's `kind` is `write` or `irreversible`.
- Build: say in the control's name, the endpoint's description or the tool's description what will change, for whom, and whether it can be undone. An OpenAPI operation and an MCP tool each describe their side effects in the description, in plain words.
- Check: for each exposed write, a reader of the description alone can say what changes and whether it is reversible.
- Evidence: the descriptions, quoted, next to the item IDs.
- Do not: leave this to MCP tool annotations. They are hints that may be ignored (RSK-13); the description carries it.
