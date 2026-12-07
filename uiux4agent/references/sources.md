# Sources

Last checked: 2026-12-07.

Protocols and risk lists for AI agents change within months. The checks in this skill are written so that they hold whatever the current version says: they describe what the service has to do, not which field of which version to set. Before implementing against a protocol, read its current official page, listed here, and follow it where it differs from anything in this skill.

## Risk lists

| Source | Used for | Where |
|---|---|---|
| OWASP Top 10 for Agentic Applications (2026 edition, published December 2025) | Agent Goal Hijack, Tool Misuse and Exploitation, Identity and Privilege Abuse | https://genai.owasp.org/top-10-for-agentic-applications-2026/ |
| OWASP Top 10 for LLM Applications | Prompt Injection, Sensitive Information Disclosure, Excessive Agency, Unbounded Consumption | https://genai.owasp.org/llm-top-10/ |
| OWASP API Security Top 10 2023 | Broken Object Level Authorization, Broken Object Property Level Authorization, Unrestricted Resource Consumption | https://owasp.org/www-project-api-security/ |

The LLM list has more than one edition and the item numbers differ between them, so this skill cites items by name.

These lists are written for the people who build agents and LLM applications. This skill applies them from the other side, to the service an agent visits: "the agent has too much permission" becomes "the service hands out a narrower credential". That translation is this skill's, not the lists'.

## Model Context Protocol

| Source | Used for | Where |
|---|---|---|
| MCP specification and documentation | tools, input schemas, authorization | https://modelcontextprotocol.io/ |
| MCP Security Best Practices | token passthrough, confused deputy | https://modelcontextprotocol.io/docs/tutorials/security/security_best_practices |
| MCP blog, "Tool annotations" (2026-03-16) | annotations are hints from the server and are not enforced by the protocol | https://blog.modelcontextprotocol.io/posts/2026-03-16-tool-annotations/ |
| OWASP MCP Security Cheat Sheet | tool input as untrusted, token audience | https://cheatsheetseries.owasp.org/cheatsheets/MCP_Security_Cheat_Sheet.html |

The specification is versioned by date and its authorization rules have changed between versions. Implement against the version the project's MCP SDK supports.

## Credentials and API description

| Source | Used for | Where |
|---|---|---|
| The OAuth 2.0 Authorization Framework (RFC 6749) | delegated authorization with consent and scopes (RSK-1, RSK-10) | https://www.rfc-editor.org/rfc/rfc6749 |
| OpenAPI Specification | describing exposed endpoints (ENT-6, OPR-2) | https://spec.openapis.org/oas/latest.html |

## The screen

| Source | Used for | Where |
|---|---|---|
| WCAG 2.2, success criterion 4.1.2 Name, Role, Value | UND-1, UND-2 | https://www.w3.org/TR/WCAG22/ |
| Playwright MCP documentation | an example of a tool that gives agents the page as an accessibility snapshot, with screenshots as an option | https://playwright.dev/mcp/introduction |
| WebMCP | browser-side tool registration by web pages | https://webmachinelearning.github.io/webmcp/ |

WebMCP is a Draft Community Group Report of the W3C Web Machine Learning Community Group. It is not a W3C standard, and at the date above browser support is experimental. Its API surface has changed between drafts; read the current draft before using it.

## What has no source

RSK-6 (records of who acted), RSK-7 (repeated and partial writes), RSK-8 (partial or old views), RSK-11 (concurrent edits) and RSK-12 (defenses built for people) have no source in the lists above. They come from ordinary practice in building web services, applied to a user that retries and acts fast. The likelihood and impact levels in `go-wrong.md` are this skill's own scale. No published measurement of how often each of these occurs with visiting agents was found.
