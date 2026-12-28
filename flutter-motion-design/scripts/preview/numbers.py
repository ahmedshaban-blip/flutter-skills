"""The rows printed under a frame."""
from .curves import NAMED_CURVES


def _px(v):
    return ("%g" % v) + " px"


def motion_numbers(prop):
    """The rows printed under the frame: exactly what the Dart code will hold."""
    motion = prop["motion"]
    rows = []
    if motion.get("row"):
        rows.append(("Row", "<b>%s</b> · %s · cost %s%s"
                     % (motion["row"], prop["mode"], motion.get("row_cost") or "?",
                        ", hero" if motion.get("row_tier") == "hero" else "")))
    if motion["curve"] and motion["curve"]["kind"] == "spring":
        spring = motion["curve"]["spring"]
        profile = motion["curve"]["profile"]
        rows.append(("Duration", "spring, settles in <b>%d ms</b>" % profile["settleMs"]))
        rows.append(("Curve", "SpringDescription(mass %g, stiffness %g, damping %g)"
                     % (spring["mass"], spring["stiffness"], spring["damping"])))
        rows.append(("Overshoot", "%s%% at %d ms"
                     % (("%g" % profile["overshootPct"]), profile["peakMs"])))
    else:
        rows.append(("Duration", "<b>%d ms</b>" % motion["duration"]))
        if motion["curve"]:
            rows.append(("Curve", motion["curve"]["label"]))
    from_state, to_state = motion["from"], motion["to"]
    dy = to_state.get("y", 0.0) - from_state.get("y", 0.0)
    dx = to_state.get("x", 0.0) - from_state.get("x", 0.0)
    if dy or dx:
        bits = []
        if dy:
            bits.append(_px(abs(dy)) + (" rise" if dy < 0 else " drop"))
        if dx:
            bits.append(_px(abs(dx)) + (" right" if dx > 0 else " left"))
        rows.append(("Travel", " + ".join(bits)))
    if "scale" in from_state or "scale" in to_state:
        rows.append(("Scale", "%g to %g" % (from_state.get("scale", 1.0),
                                            to_state.get("scale", 1.0))))
    if "opacity" in from_state or "opacity" in to_state:
        rows.append(("Opacity", "%g to %g" % (from_state.get("opacity", 1.0),
                                              to_state.get("opacity", 1.0))))
    moved = len(prop["targets"])
    if motion["stagger"]:
        steps = min(max(0, moved - 1), motion["staggerMax"] - 1)
        rows.append(("Stagger", "<b>%d ms</b> between items, max %d (%d items, %d ms spread)"
                     % (motion["stagger"], motion["staggerMax"], moved, steps * motion["stagger"])))
    elif moved == 1:
        rows.append(("Stagger", "none, one element"))
    else:
        rows.append(("Stagger", "none, all %d together" % moved))
    if prop["exit"]:
        curve = prop["exit"]["curve"]
        label = curve["label"] if curve else "same curve"
        rows.append(("Exit", "<b>%s ms</b> · %s" % (prop["exit"]["duration"], label)))
    enter_total = motion["duration"] + min(max(0, len(prop["targets"]) - 1),
                                           motion["staggerMax"] - 1) * motion["stagger"]
    rows.append(("Total", "%d ms%s" % (enter_total,
                                       ", plus the exit" if prop["exit"] else "")))
    return rows


def dart_snippet(prop):
    motion = prop["motion"]
    lines = ["// %s - %s" % (prop["id"], prop["mode"])]
    curve = motion["curve"]
    if curve and curve["kind"] == "spring" and curve.get("dart"):
        lines.append("const SpringDescription spring = %s;" % curve["dart"])
        lines.append("controller.animateWith(SpringSimulation(spring, 0, 1, 0));")
        lines.append("// the page solves the same spring: mass %g, stiffness %g, damping %g, %s%% overshoot"
                     % (curve["spring"]["mass"], curve["spring"]["stiffness"],
                        curve["spring"]["damping"], "%g" % curve["profile"]["overshootPct"]))
    elif curve and curve["kind"] == "spring":
        spring = curve["spring"]
        lines.append("const SpringDescription spring = SpringDescription(")
        lines.append("  mass: %g, stiffness: %g, damping: %g," % (
            spring["mass"], spring["stiffness"], spring["damping"]))
        lines.append(");")
        lines.append("controller.animateWith(SpringSimulation(spring, 0, 1, 0));")
        lines.append("// settles in %d ms, %s%% overshoot"
                     % (curve["profile"]["settleMs"], "%g" % curve["profile"]["overshootPct"]))
    else:
        lines.append("const Duration enter = Duration(milliseconds: %d);" % motion["duration"])
        if curve:
            if curve["name"] in NAMED_CURVES:
                lines.append("const Curve enterCurve = Curves.%s; // Cubic(%s)"
                             % (curve["name"], ", ".join("%g" % p for p in curve["points"])))
            else:
                lines.append("const Curve enterCurve = Cubic(%s);"
                             % ", ".join("%g" % p for p in curve["points"]))
    from_state, to_state = motion["from"], motion["to"]
    if from_state.get("y") or to_state.get("y"):
        lines.append("const double rise = %g; // Offset(0, %g) -> Offset.zero"
                     % (from_state.get("y", 0.0), from_state.get("y", 0.0)))
    if "scale" in from_state or "scale" in to_state:
        lines.append("const double scaleFrom = %g; // -> %g"
                     % (from_state.get("scale", 1.0), to_state.get("scale", 1.0)))
    if motion["stagger"]:
        lines.append("const Duration stagger = Duration(milliseconds: %d); // max %d items"
                     % (motion["stagger"], motion["staggerMax"]))
    if prop["exit"]:
        exit_curve = prop["exit"]["curve"]
        name = exit_curve["name"] if exit_curve else "easeInCubic"
        if name in NAMED_CURVES:
            lines.append("const Duration exit = Duration(milliseconds: %d); // Curves.%s"
                         % (prop["exit"]["duration"], name))
    lines.append("// gate: MediaQuery.maybeOf(context)?.disableAnimations ?? false")
    lines.append("//       -> jump to the end state, no movement")
    return "\n".join(lines)


# ---------------------------------------------------------------- blocks
