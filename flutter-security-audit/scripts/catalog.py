"""The catalogue: every check, assembled from the per-group entry modules.

Nothing here decides a verdict. An entry supplies the IDs a finding must cite
and the default severity the agent moves by reachability.
"""

import entries_auth
import entries_code
import entries_crypto
import entries_network
import entries_platform
import entries_privacy
import entries_resilience
import entries_storage

MASVS_VERSION = "2.1.0"

PROFILES = ["MAS-L1", "MAS-L2", "MAS-R", "MAS-P"]

GROUPS = ["storage", "crypto", "auth", "network", "platform", "code", "resilience", "privacy"]

_MODULES = (
    entries_storage, entries_crypto, entries_auth, entries_network,
    entries_platform, entries_code, entries_resilience, entries_privacy,
)

CHECKS = {}
for _module in _MODULES:
    CHECKS.update(_module.CHECKS)


def entry(check_id):
    return CHECKS[check_id]


def in_profiles(check_id, profiles):
    return CHECKS[check_id]["profile"] in profiles


def group_of(check_id):
    return CHECKS[check_id]["group"]


def group_checks(group):
    return [check_id for check_id in CHECKS if CHECKS[check_id]["group"] == group]


def make(check_id, severity=None, confidence="verified", reach="release", title=None,
         impact=None, fix=None, evidence=None, note=None):
    """One finding, with the catalogue's IDs filled in."""
    item = CHECKS[check_id]
    return {
        "check": check_id,
        "title": title or item["title"],
        "severity": severity or item["severity"],
        "confidence": confidence,
        "reach": reach,
        "control": item["control"],
        "maswe": item["maswe"],
        "top10": item["top10"],
        "profile": item["profile"],
        "impact": impact or item["impact"],
        "fix": fix or item["fix"],
        "evidence": evidence or [],
        "note": note,
    }


def blocked(check_id, reason):
    return {"check": check_id, "blocked": True, "reason": reason}


def skipped(check_id, reason):
    return {"check": check_id, "skipped": True, "reason": reason}
