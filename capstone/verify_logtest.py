#!/usr/bin/env python3
"""Validate the final Wazuh logtest rule, not arbitrary IDs in input."""
import re
import sys

def matches(output, expected):
    output = re.sub(r"\x1b\[[0-?]*[ -/]*[@-~]", "", output)
    sections = re.split(r"(?m)^\s*\*\*Phase 3:.*$", output)
    if len(sections) < 2:
        return False
    section = sections[-1]
    ids = re.findall(r"""(?m)^[ \t]*id:[ \t]*['"]?(\d+)['"]?[ \t]*\r?$""", section)
    return ids == [str(expected)] and bool(re.search(r"(?m)^\s*\*\*Alert to be generated\.[ \t]*\r?$", section))

if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("Usage: verify_logtest.py EXPECTED_RULE_ID < logtest_output")
    sys.exit(0 if matches(sys.stdin.read(), sys.argv[1]) else 1)
