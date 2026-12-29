"""The verification ladder's last rung: record why a build was not verified.

The ladder is ga verify, then scripts/verify.mjs, then this. It never stops the
work: it writes the status the report must carry and exits 0.
"""

import argparse
import json
import sys
from pathlib import Path

FORBIDDEN = ("verified", "tested", "working")


def status(reason, command, tried):
    return {
        "status": "NOT VERIFIED",
        "reason": reason,
        "would_settle_it": command,
        "tried": list(tried),
    }


def write(out, payload):
    text = json.dumps(payload, indent=2)
    lowered = (payload.get("reason", "") + payload.get("would_settle_it", "")).lower()
    claimed = [word for word in FORBIDDEN if word in lowered and "not " not in lowered]
    if not payload.get("reason") or not payload.get("would_settle_it"):
        raise ValueError("a reason and the command that would settle it are both required")
    if claimed:
        raise ValueError("an unverified build cannot be described with: %s" % ", ".join(claimed))
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(text + "\n", encoding="utf-8")
    return out


def main(argv=None):
    parser = argparse.ArgumentParser(prog="verify_status.py")
    parser.add_argument("--reason", required=True, help="why neither path could run")
    parser.add_argument("--command", required=True, help="the command that would settle it")
    parser.add_argument("--tried", action="append", default=[], help="a path that was tried")
    parser.add_argument("--out", default="qa/not-verified.json")
    args = parser.parse_args(argv)
    payload = status(args.reason, args.command, args.tried)
    try:
        out = write(Path(args.out), payload)
    except ValueError as error:
        print("verify_status: %s" % error, file=sys.stderr)
        return 2
    print("NOT VERIFIED: %s. Settle it with: %s" % (args.reason, args.command))
    print("status: %s" % out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
