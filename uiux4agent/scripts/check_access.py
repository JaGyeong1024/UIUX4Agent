#!/usr/bin/env python3
"""Check an agent access declaration (docs/agent/access.json).

Usage:
    python3 check_access.py docs/agent/access.json [--strict]

Prints the number of items by entrance and level, then five lists. An
entrance that items are proposed for and that is not in "entrances" yet is
counted with "(proposed)" after its name.
    errors      the file breaks the format or a fixed rule
    warnings    something to look at again
    undecided   items a visiting agent can reach that nobody has decided on
    to build    blocks that are decided but have no enforcement point yet
    unverified  decided items, and flows of decided items, with no evidence

Exit code: 0 when there are no errors, 1 when there are or when the file is
not valid JSON in UTF-8, 2 when the file cannot be opened. With --strict the exit code is also 1 while anything is
undecided, to build or unverified.

Standard library only. Python 3.8 or later.
"""

import json
import re
import sys

ENTRANCES = ("screen", "api", "mcp")
KINDS = ("read", "write", "irreversible")
LEVELS = ("reachable", "exposed", "blocked")
CONFIRMS = ("none", "agent", "person")
UNDECLARED = ("blocked", "reachable")
TEXT_FIELDS = (
    "id", "entrance", "target", "does", "kind", "level", "proposed",
    "reason", "decided_by", "decided_on", "enforced_at", "confirm",
)
DATE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
ITEM_ID = re.compile(r"^A-\d{3,}$")
FLOW_ID = re.compile(r"^FL-\d{2,}$")
ENTRY_ID = re.compile(r"^V-\d{3,}$")
# A file reference: a path (src/middleware/scope.ts:31), a file with a line
# (app.py:14), or the file a removed route was registered in (app.py removed).
FILE_REFERENCE = re.compile(
    r"[\w.-]+/[\w./-]+|[\w-]+\.\w+:\d+|[\w-]+\.\w+\b.*\bremoved\b"
)
# Folder names that usually hold code running in the browser, and folder
# names that mark server code even inside such a folder (pages/api/...).
CLIENT_FOLDERS = {"client", "frontend", "web", "ui", "components", "pages", "public"}
SERVER_FOLDERS = {"api", "server", "backend", "middleware", "routes"}
TEMPLATE_SERVICE = "example-shop"


def text(entry, field):
    value = entry.get(field, "")
    return value.strip() if isinstance(value, str) else ""


def one_of(values):
    return ", ".join(values[:-1]) + " or " + values[-1]


def looks_like_browser_code(where):
    folders = set(re.split(r"[/\\\s:()]+", where.lower()))
    return bool(CLIENT_FOLDERS & folders) and not SERVER_FOLDERS & folders


def check_evidence(entry, name, errors):
    """Return True when evidence holds at least one well-formed entry ID."""
    evidence = entry.get("evidence")
    if not isinstance(evidence, list):
        errors.append(
            f'{name}: "evidence" must be a list of entry IDs from '
            'verification.md, such as ["V-001"]'
        )
        return False
    for entry_id in evidence:
        if not isinstance(entry_id, str) or not ENTRY_ID.match(entry_id):
            errors.append(
                f"{name}: evidence {entry_id!r} is not an entry ID such as V-001"
            )
    return bool(evidence)


def check(data):
    errors, warnings, undecided, to_build, unverified = [], [], [], [], []
    counts = {}
    result = (errors, warnings, undecided, to_build, unverified, counts)

    if not isinstance(data, dict):
        errors.append("the file must contain one JSON object")
        return result

    service = data.get("service")
    if not isinstance(service, str) or not service.strip():
        errors.append('"service" is missing')
    elif service.strip() == TEMPLATE_SERVICE:
        warnings.append(
            "the file still describes the template's example service "
            '("example-shop"); replace its content with the project\'s own'
        )

    updated = data.get("updated")
    if not isinstance(updated, str) or not DATE.match(updated):
        errors.append('"updated" must be a date written as YYYY-MM-DD')

    entrances = data.get("entrances")
    if not isinstance(entrances, list) or not entrances:
        errors.append('"entrances" must list the entrances that exist today')
        entrances = []
    for entrance in entrances:
        if entrance not in ENTRANCES:
            errors.append(f'"entrances" contains {entrance!r}; use {one_of(ENTRANCES)}')

    undeclared = data.get("undeclared")
    if undeclared not in UNDECLARED:
        errors.append(f'"undeclared" must be {one_of(UNDECLARED)}')
    elif undeclared == "reachable" and {"api", "mcp"} & set(
        e for e in entrances if isinstance(e, str)
    ):
        warnings.append(
            '"undeclared" is "reachable": endpoints and tools that are not '
            "listed are not refused to agent credentials"
        )

    items = data.get("items")
    if not isinstance(items, list):
        errors.append('"items" must be a list')
        items = []
    flows = data.get("flows")
    if not isinstance(flows, list):
        errors.append('"flows" must be a list (empty when nothing is exposed)')
        flows = []

    levels = {}
    proposed_exposed = set()
    for position, item in enumerate(items, start=1):
        if not isinstance(item, dict):
            errors.append(f"item {position}: must be a JSON object")
            continue
        name = text(item, "id") or f"item {position}"

        missing = [f for f in TEXT_FIELDS + ("evidence",) if f not in item]
        if missing:
            errors.append(f"{name}: missing {', '.join(missing)}")
            continue
        wrong = [f for f in TEXT_FIELDS if not isinstance(item[f], str)]
        if wrong:
            errors.append(f"{name}: {', '.join(wrong)} must be text")
            continue

        if not ITEM_ID.match(name):
            errors.append(f"{name}: id must look like A-001")
        if name in levels:
            errors.append(f"{name}: id is used more than once")

        entrance, kind = text(item, "entrance"), text(item, "kind")
        level, confirm = text(item, "level"), text(item, "confirm")
        proposed = text(item, "proposed")
        decided_by, decided_on = text(item, "decided_by"), text(item, "decided_on")

        ok = True
        for value, allowed, field in (
            (entrance, ENTRANCES, "entrance"), (kind, KINDS, "kind"),
            (level, LEVELS, "level"), (confirm, CONFIRMS, "confirm"),
        ):
            if value not in allowed:
                errors.append(f"{name}: {field} must be {one_of(allowed)}")
                ok = False
        if proposed and proposed not in LEVELS:
            errors.append(f"{name}: proposed must be empty or {one_of(LEVELS)}")
        for field in ("target", "does"):
            if not text(item, field):
                errors.append(f"{name}: {field} is empty")
        has_evidence = check_evidence(item, name, errors)
        if not ok:
            continue

        levels[name] = level
        column = entrance if entrance in entrances else f"{entrance} (proposed)"
        counts[(column, level)] = counts.get((column, level), 0) + 1
        label = f"{name}  {entrance}  {text(item, 'target')}"

        if not decided_by:
            if level != "reachable":
                errors.append(
                    f"{name}: level is {level!r} but nobody decided it; an "
                    "undecided item is reachable, with the proposal in proposed"
                )
            else:
                undecided.append(label)
                if proposed == "exposed":
                    proposed_exposed.add(name)
                elif not proposed:
                    warnings.append(f"{name}: undecided and no level is proposed")
            if decided_on:
                errors.append(f"{name}: decided_on is set but decided_by is empty")
            continue

        if not DATE.match(decided_on):
            errors.append(f"{name}: decided_on must be a date written as YYYY-MM-DD")
        if proposed:
            warnings.append(f"{name}: decided, so proposed should be empty")
        if not text(item, "reason"):
            errors.append(f"{name}: decided, but no reason is given")
        if kind == "read" and confirm != "none":
            warnings.append(f"{name}: a read does not need confirm {confirm!r}")

        if level == "reachable":
            continue

        if level == "blocked":
            where = text(item, "enforced_at")
            if not where:
                to_build.append(label)
                continue
            elif not FILE_REFERENCE.search(where):
                errors.append(
                    f"{name}: enforced_at is {where!r}; name the server file "
                    "and line that refuses the visiting agent, or the file a "
                    "removed route was registered in (FIX-1)"
                )
            elif looks_like_browser_code(where):
                warnings.append(
                    f"{name}: enforced_at points into what looks like browser "
                    "code; a block is enforced on the server (FIX-1)"
                )
        elif kind == "irreversible" and confirm != "person":
            warnings.append(
                f"{name}: an irreversible action is exposed without a step "
                "only the person can complete (RSK-3)"
            )

        if not has_evidence:
            unverified.append(label)

    in_a_flow = set()
    seen_flows = set()
    for position, flow in enumerate(flows, start=1):
        if not isinstance(flow, dict):
            errors.append(f"flow {position}: must be a JSON object")
            continue
        name = text(flow, "id") or f"flow {position}"
        if not FLOW_ID.match(name):
            errors.append(f"{name}: id must look like FL-01")
        if name in seen_flows:
            errors.append(f"{name}: id is used more than once")
        seen_flows.add(name)
        task = text(flow, "task")
        if not task:
            errors.append(f"{name}: task is empty")
        members = flow.get("items")
        if not isinstance(members, list) or not members:
            errors.append(f'{name}: "items" must list at least one item ID')
            members = []
        for member in members:
            if not isinstance(member, str):
                errors.append(f"{name}: item {member!r} must be an item ID such as A-001")
            elif member not in levels:
                errors.append(f"{name}: item {member!r} is not in the declaration")
            else:
                in_a_flow.add(member)
                if levels[member] != "exposed" and member not in proposed_exposed:
                    warnings.append(
                        f"{name}: item {member} is {levels[member]}, not exposed"
                    )
        waits_for_decision = any(
            isinstance(m, str) and m in proposed_exposed for m in members
        )
        if "evidence" not in flow:
            errors.append(f"{name}: missing evidence")
        elif not check_evidence(flow, name, errors) and not waits_for_decision:
            unverified.append(f"{name}  flow  {task}")

    for name, level in levels.items():
        if level == "exposed" and name not in in_a_flow:
            warnings.append(
                f"{name}: exposed, but part of no flow, so no visiting agent "
                "will be asked to use it"
            )

    return result


def print_list(title, lines):
    print(f"{title}: {len(lines)}")
    for line in lines:
        print(f"  - {line}")


def main(argv):
    options = [a for a in argv[1:] if a.startswith("--")]
    paths = [a for a in argv[1:] if not a.startswith("--")]
    if len(paths) != 1 or any(o != "--strict" for o in options):
        print(__doc__.strip(), file=sys.stderr)
        return 2

    # Text from the file is printed back. Characters the terminal cannot
    # encode are written as escapes instead of stopping the script.
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(errors="backslashreplace")

    try:
        with open(paths[0], encoding="utf-8") as handle:
            data = json.load(handle)
    except OSError as error:
        print(f"cannot read {paths[0]}: {error}", file=sys.stderr)
        return 2
    except ValueError as error:  # invalid JSON, or bytes that are not UTF-8
        print(f"{paths[0]} is not valid JSON in UTF-8: {error}", file=sys.stderr)
        return 1
    except RecursionError:
        print(f"{paths[0]} is nested too deeply to be a declaration", file=sys.stderr)
        return 1

    errors, warnings, undecided, to_build, unverified, counts = check(data)

    print("items by entrance and level:")
    for (entrance, level), number in sorted(counts.items()):
        print(f"  {entrance:17} {level:10} {number}")
    if not counts:
        print("  none")
    print_list("errors", errors)
    print_list("warnings", warnings)
    print_list("undecided", undecided)
    print_list("to build", to_build)
    print_list("unverified", unverified)

    if errors:
        return 1
    if "--strict" in options and (undecided or to_build or unverified):
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
