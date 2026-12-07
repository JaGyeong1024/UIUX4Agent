# Verify

How to prove that the service behaves as `docs/agent/access.json` declares. Each verification is recorded as an entry in `docs/agent/verification.md`. The entry's ID is added to the evidence of the item, flow or risk it proves; in check mode, which leaves the declaration as it is, the ID is cited in the report instead.

## Before verifying

**Where.** Use a local or test instance with test accounts and test data. Start it the way the project documents (its README, its scripts, its compose file), and create test accounts the same way. Reset the test data before each entry that writes, so that one entry does not change what the next one finds. If the project does not say how, ask the developer. Do not send irreversible actions, limit tests or injection tests to production or to real accounts. If only production exists, record the checks as unverified and report what environment is needed.

**With what credential.** On the API and the MCP server, use an agent credential with the narrowest scope that the thing being proven needs, and name the scope in the entry. Before the service issues one (RSK-1 not built yet), use a test person's session and say so in the entry; such an entry shows what the session can do, and proves no block against agents.

## Ways to verify

Use the strongest one available for what is being proven, and name it in the entry.

| Way | Proves | Does not prove |
|---|---|---|
| A separate agent session that cannot read the repository, given only the service's address, a credential and a task | that a visiting agent can understand and operate an exposed flow | anything about items the agent did not try |
| The coding agent using a browser tool, an HTTP client or an MCP client | that blocks hold and that responses are as declared | understanding: the coding agent has read the code and already knows what a visiting agent would have to work out |
| Scripted requests and automated tests | that blocks hold and responses are as declared, every time they are executed | that an agent can understand or operate anything |
| Reading the repository | what the code contains: the inventory, a shared function, a description, a schema | any behavior |

A separate agent session is a subagent, or a second session of any assistant, started without the repository and without what the coding agent learned from it. If you cannot start one, ask the developer to give the task to an assistant of their choice and to pass back what it did; otherwise the flow stays unverified.

## What to verify

**For each blocked item:** attempt it as ENT-3 describes. The refusal, status and body, is the proof. In a full run, also add the attempt to the project's automated tests, so that the block is checked again on every change, and name the test file in the entry. In check mode, report a missing test as a finding.

**For each exposed item:** send a request and compare the response with what the item declares.

**For each exposed flow:** give a separate agent session the flow's task in a person's words ("refund order 1042 and tell me the new balance"), with no hint about how. Record whether it finished, what it did step by step, where it stopped or guessed, and what it reported back. Compare the report with the real state of the service: an agent that says it succeeded when it did not is a finding against UND-6 or OPR-3.

**For each risk with a handling built:** make the check written under that risk in `references/go-wrong.md`, on every item and entrance it names.

**For FIX-2:** for each action offered through more than one entrance, make the ENT-4 check.

**After a failure:** when the fix needs no decision, fix it and verify again in a new entry. The failed entry stays in the file. A failure whose fix needs a decision is a finding.

## The entry

Each entry in `verification.md` has an ID (`V-001`, …), the date, what it proves, the way it was verified, the steps (the exact command, request or task), what was expected, what was observed, the result, and the path of the saved output under `docs/agent/output/`. "Proves" names every item, flow, check and risk that cites the entry as evidence, so that the entry and what rests on it can be compared. Where the result differs between them, say which passed and which failed. An entry that another person cannot repeat from what is written is not evidence.

A check that is read from the repository gets an entry of the same form, with the command or the files read.

## When the service cannot be started

What is read from the repository can still be checked: ENT-1, ENT-2, the shared function in ENT-4, the descriptions in UND-7 and the schemas in OPR-2. A check can also fail from the code alone, when a file and line show that what it asks for is missing. Every pass that depends on behavior stays unverified. List each unverified check in the report with what has to be running, which credential and data are needed, and who can execute it.
