"""Which area a proposal belongs to, and the order it is listed in."""
from .fields import _num


def group_of(problems, path, prop):
    """The area header this proposal sits under. Ungrouped proposals share one."""
    group = prop.get("group")
    if group is None:
        return "Proposals"
    if not isinstance(group, str) or not group.strip():
        problems.add("%s.group" % path, "must be a non-empty string when given")
        return "Proposals"
    return group.strip()


def order_of(problems, path, prop, index):
    """Where the proposal sits inside its group. Defaults to the order it was written."""
    return _num(problems, path, prop, "order", lo=0, hi=1000, required=False, default=index)
