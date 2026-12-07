# uiux4agent

UI/UX for agents: a skill for AI coding agents that makes a web service usable by the AI agents that visit it, and safe against their mistakes and misuse.

A **visiting agent** is an AI agent that reaches a service from outside on someone's behalf. It drives the screen in a browser, calls the API, or uses an MCP server. The skill works on a service that exists or is being built. It does not restyle the screen.

## Why

AI assistants that act for people have started to use services directly. The expectation behind this skill is that a service an agent can use will be used through that agent, and recommended by it, more often than a service it cannot use. That is an expectation, not a measured result.

Visiting agents arrive whether or not a service prepares for them: any screen a person can use, an agent in that person's browser can use too. So every service already has three kinds of things, usually without having chosen:

- things a visiting agent **can reach**, because nobody decided otherwise;
- things the service **means to offer** to agents;
- things the service **means to refuse** to agents.

The skill calls these levels `reachable`, `exposed` and `blocked`. It has the developer choose a level for each thing, makes the exposed ones easy for an agent to understand and operate, makes the blocked ones actually blocked, and builds in handling for what goes wrong when the user is an agent.

### An example

A shop asks "Refund this order?" in a dialog before refunding. The dialog is on the screen. The endpoint behind it takes one request and refunds. An agent that calls the endpoint, or an MCP tool wrapped around it, refunds with nobody having confirmed. The skill finds the endpoint and asks the developer whether agents may refund. If they may, it moves the confirmation to the server, so that a refund started by an agent waits until the customer enters their password again.

## What it does

The skill treats the visiting agent as a user of the service. A user has to get in, understand, operate, and be kept from doing harm when something goes wrong. Those are its four parts.

| Part | Question | Checks |
|---|---|---|
| Enter | Where can a visiting agent get in, and was each item decided? | ENT-1 to ENT-6 |
| Understand | Can it read the screen and the data in the same context as the person? | UND-1 to UND-7 |
| Operate | Can it carry out and write what it is allowed to? | OPR-1 to OPR-8 |
| Go wrong | What happens when it makes a mistake or is misused? | RSK-1 to RSK-13 |

- **The developer decides.** The coding agent reads the repository and proposes a level for each item and a handling for each risk, with the place in the code and the reason. It then stops, and builds only what the developer decided.
- **Two rules are fixed.** A block is enforced on the server, never only in the page. Every entrance passes the same authorization and validation.
- **Risks are rated from the code.** Each of the thirteen risks gets a row. One whose condition does not hold is recorded as not applicable. The others get a likelihood read from the code and an impact, which together give a proposed handling: required, planned or accepted. A proposal the developer lowers is listed in every report, before the findings, for as long as it stands.
- **Only evidence counts.** A block is proven by a refused attempt, an exposed flow by an agent completing its task. What could not be run is reported as unverified, with what is needed to run it.
- **Changes people or other programs would notice need approval.** Added visible text and changed API responses are listed in `docs/agent/decisions.md` and approved before they are built.
- **A declaration that a script checks.** `docs/agent/access.json` in the project lists every item, its level and who decided. `scripts/check_access.py` prints the items by entrance and level, then errors, warnings, undecided items, blocks that are decided but not built, and decided items and flows with no evidence.

## What it is not

- Not a way to hand your UI/UX work to an agent. The agent in the name is the one that visits your service, not the one that writes your code.
- Not a design skill. Layout, color, type and existing wording stay as they are.
- Not a skill for building agents.
- Not a security audit. It covers what follows from agents being users. It does not replace a review of the service's security as a whole.

## Install

```
git clone https://github.com/JaGyeong1024/UIUX4Agent.git
```

The skill is the inner `uiux4agent/` folder, the one that contains `SKILL.md`.

### Claude Code

Copy that folder into one of:

- `~/.claude/skills/` to use it in all projects
- `.claude/skills/` inside a project to use it there

### Other agents

Some agents read the same `SKILL.md` folder format; check your agent's documentation. Otherwise, put the folder where the agent can read it and add a line to the instruction file it reads (`AGENTS.md`, `GEMINI.md`):

```
When asked to run uiux4agent, read path/to/uiux4agent/SKILL.md and follow it.
```

The script needs Python 3.8 or later and no packages.

## Use

The skill loads only when you name it:

```
run uiux4agent
uiux4agent check
uiux4agent go wrong
```

- `run uiux4agent` reads the repository, writes the declaration, the risk proposals and the list of changes, asks you to decide, builds what you decided, and verifies it.
- `uiux4agent check` compares the current state with the declaration and changes no code.
- Naming one of the four parts (`enter`, `understand`, `operate`, `go wrong`) runs that part only. The last three need the declaration that `enter` or a full run writes.
- Naming an area of the service (`run uiux4agent for the orders API`) limits the run to it.

The skill writes its questions, reports and project files in your language and keeps IDs, field names and fixed words in English.

## Layout

```
uiux4agent/
  SKILL.md              terms, the four parts, levels, who decides, the steps, evidence, reporting
  references/
    enter.md            entrances, what else is reachable, the declaration file, ENT-1 to ENT-6
    understand.md       UND-1 to UND-7
    operate.md          OPR-1 to OPR-8
    go-wrong.md         how risks are rated and decided, RSK-1 to RSK-13
    verify.md           how to prove behavior with requests and with a visiting agent
    sources.md          the risk lists and protocol documents behind the checks, with the date checked
  templates/            access.json, risks.md, decisions.md, verification.md, report.md: one worked example across the five
  scripts/
    check_access.py     checks docs/agent/access.json
```

`SKILL.md` is read at every invocation. The other files are read when the step that needs them is reached.

## Limitations

- On the screen, an agent working inside a person's session looks like that person. The service can refuse it in three ways only: by removing the route, by a step only the person can complete (such as entering the password again), or by a defense against automation that the server verifies. Everything else on the screen is recorded as exposed or left reachable.
- A service cannot make a visiting agent ignore instructions hidden in content it reads. The skill lowers the odds and limits the damage through narrower permissions and confirmation by the person.
- The likelihood and impact scale is the skill's own. No published measurement of how often each risk occurs with visiting agents was found.
- Agent protocols change within months. `references/sources.md` gives the date its contents were checked, and the skill tells the coding agent to read the current official documentation before implementing.
- Checks that need a running service stay unverified without one.
- The skill has not been evaluated in controlled comparisons against working without it.

## Related

[product-ui-workflow](https://github.com/JaGyeong1024/product-ui-workflow) is for the people who look at the screen: it plans, designs, builds and checks dashboards, admin consoles and internal tools. uiux4agent is for the agents that visit the service. Each works without the other.

## License

MIT. See [LICENSE](LICENSE).
