"""Every check, and the tools that add a second opinion.

A crashing check becomes a blocked check, never a pass. A tool that is absent
returns nothing, because the script check for that area already ran; the tools
step tells the person what the tool would have added.
"""

import catalog
import checks_auth
import checks_build
import checks_code
import checks_crypto
import checks_network
import checks_network2
import checks_platform
import checks_platform2
import checks_privacy
import checks_resilience2
import checks_storage
import checks_storage2
import tool_apkleaks
import tool_gitleaks
import tool_osv
import tool_semgrep

RUNNERS = {}
for _module in (checks_storage, checks_storage2, checks_crypto, checks_auth, checks_network,
                checks_network2, checks_platform, checks_platform2, checks_code, checks_build,
                checks_resilience2, checks_privacy):
    RUNNERS.update(_module.RUNNERS)
RUNNERS["CD-03"] = tool_osv.scan

TOOL_SOURCES = (tool_gitleaks.findings, tool_apkleaks.findings, tool_semgrep.findings)


def run_all(project, profiles):
    results = {}
    for check_id, runner in RUNNERS.items():
        if not catalog.in_profiles(check_id, profiles):
            continue
        try:
            results[check_id] = runner(project)
        except Exception as error:  # a crashing check is blocked, never a pass
            results[check_id] = [catalog.blocked(
                check_id, "check crashed: %s: %s" % (type(error).__name__, error))]
    for source in TOOL_SOURCES:
        try:
            extra = source(project)
        except Exception:
            extra = []
        for item in extra:
            if catalog.in_profiles(item["check"], profiles):
                results.setdefault(item["check"], []).append(item)
    return results
