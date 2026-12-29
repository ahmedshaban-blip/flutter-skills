"""Small text helpers shared by the checks."""

COMMENT_START = ("//", "/*", "*", "#", "<!--")


def redact(line, value):
    """The evidence line with the secret replaced. Never returns the value."""
    if not value:
        return line.strip()
    return line.replace(value, "***").strip()


def is_comment(line):
    return line.strip().startswith(COMMENT_START)


def block(text, number, after=3):
    """The matched line plus a few lines after it, joined."""
    lines = text.splitlines()
    start = max(number - 1, 0)
    return "\n".join(lines[start:start + after + 1])
