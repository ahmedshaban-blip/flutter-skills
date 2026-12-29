"""Tool detection. Reports what is present, what is missing, and how to install it.

Never installs. The agent asks, then runs what the person approved.
"""

import shutil

TOOLS = [
    {
        "name": "flutter",
        "serves": ["ST-01", "ST-06"],
        "adds": "flutter analyze as a second opinion: project lints, unused code, avoid_print when enabled",
        "cannot": "tell security intent; it reports a lint, not a defect",
        "install": "Install the Flutter SDK, then run flutter --version",
        "page": "https://docs.flutter.dev/get-started/install",
        "network": False,
    },
    {
        "name": "gitleaks",
        "serves": ["ST-01", "ST-02"],
        "adds": "entropy and pattern scanning across the tree, including files the Dart scan skips",
        "cannot": "say whether a secret is live or publishable",
        "install": "brew install gitleaks, or put a release binary on PATH",
        "page": "https://github.com/gitleaks/gitleaks",
        "network": False,
    },
    {
        "name": "osv-scanner",
        "serves": ["CD-03"],
        "required": True,
        "adds": "known advisories for the resolved versions in pubspec.lock (Phase 2 checks)",
        "cannot": "prove the vulnerable path is reachable",
        "install": "brew install osv-scanner, or go install github.com/google/osv-scanner/v2/cmd/osv-scanner@latest",
        "page": "https://google.github.io/osv-scanner/",
        "network": True,
    },
    {
        "name": "apkleaks",
        "serves": ["ST-01"],
        "adds": "strings and secrets inside a built APK (Phase 2 artifact checks)",
        "cannot": "see anything not in the artifact it is given",
        "install": "pipx install apkleaks",
        "page": "https://github.com/dwisiswant0/apkleaks",
        "network": True,
    },
    {
        "name": "semgrep",
        "serves": ["NW-01", "PL-03", "ST-06"],
        "adds": "rules over Kotlin, Swift and config files (Phase 2)",
        "cannot": "cover Dart: Semgrep's Dart support is experimental",
        "install": "pipx install semgrep",
        "page": "https://semgrep.dev/docs/getting-started/",
        "network": True,
    },
]


def detect():
    state = {}
    for tool in TOOLS:
        state[tool["name"]] = "present" if shutil.which(tool["name"]) else "absent"
    return state


def proposal(state):
    """The missing tools, with the checks each would serve, ready to print."""
    missing = []
    for tool in TOOLS:
        if state.get(tool["name"]) == "present":
            continue
        missing.append({
            "tool": tool["name"],
            "serves": tool["serves"],
            "adds": tool["adds"],
            "cannot": tool["cannot"],
            "install": tool["install"],
            "page": tool["page"],
            "needs_network": tool["network"],
        })
    return missing


def report(root):
    state = detect()
    return {
        "root": str(root),
        "bundled_scanner": "present",
        "tools": state,
        "missing": proposal(state),
        "note": "Nothing is installed by this command. Ask before running any install line.",
    }


def missing_by_check(state):
    """check id -> the missing tools that would have strengthened it."""
    out = {}
    for tool in TOOLS:
        if state.get(tool["name"]) == "present":
            continue
        for check_id in tool["serves"]:
            out.setdefault(check_id, []).append(tool["name"])
    return out


def required_missing(state):
    """Tools whose check has no offline substitute, when they are absent."""
    return [tool["name"] for tool in TOOLS
            if tool.get("required") and state.get(tool["name"]) != "present"]
