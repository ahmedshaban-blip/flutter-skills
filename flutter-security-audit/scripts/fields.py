"""The shape every catalogue entry has, and the one builder that makes one."""

FIELDS = ("title", "control", "maswe", "top10", "profile", "group", "severity", "impact", "fix")


def build(raw):
    return dict((key, dict(zip(FIELDS, value))) for key, value in raw.items())
