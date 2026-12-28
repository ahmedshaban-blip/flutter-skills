"""Flutter's Cubic and SpringSimulation, solved."""
import math


SPRING_TOLERANCE = 1e-3


NAMED_CURVES = {
    "linear": (0.0, 0.0, 1.0, 1.0),
    "ease": (0.25, 0.1, 0.25, 1.0),
    "easeIn": (0.42, 0.0, 1.0, 1.0),
    "easeOut": (0.0, 0.0, 0.58, 1.0),
    "easeInOut": (0.42, 0.0, 0.58, 1.0),
    "fastOutSlowIn": (0.4, 0.0, 0.2, 1.0),
    "easeInCubic": (0.55, 0.055, 0.675, 0.19),
    "easeOutCubic": (0.215, 0.61, 0.355, 1.0),
    "easeInOutCubic": (0.645, 0.045, 0.355, 1.0),
    "easeInQuart": (0.895, 0.03, 0.685, 0.22),
    "easeOutQuart": (0.165, 0.84, 0.44, 1.0),
    "easeInQuint": (0.755, 0.05, 0.855, 0.06),
    "easeOutQuint": (0.23, 1.0, 0.32, 1.0),
    "easeInOutQuint": (0.86, 0.0, 0.07, 1.0),
    "easeOutBack": (0.175, 0.885, 0.32, 1.275),
    "easeInBack": (0.6, -0.28, 0.735, 0.045),
    "easeInOutBack": (0.68, -0.55, 0.265, 1.55),
    "easeOutExpo": (0.19, 1.0, 0.22, 1.0),
    "easeInOutSine": (0.445, 0.05, 0.55, 0.95),
}


def _bezier(a, b, u):
    m = 1.0 - u
    return 3.0 * a * m * m * u + 3.0 * b * m * u * u + u * u * u


def cubic_value(points, t):
    """Flutter's Cubic.transform: bisect the x polynomial, read y."""
    if t <= 0.0:
        return 0.0
    if t >= 1.0:
        return 1.0
    p1x, p1y, p2x, p2y = points
    lo, hi, u = 0.0, 1.0, t
    for _ in range(60):
        est = _bezier(p1x, p2x, u)
        if abs(est - t) < 1e-9:
            break
        if est < t:
            lo = u
        else:
            hi = u
        u = (lo + hi) / 2.0
    return _bezier(p1y, p2y, u)


def spring_offset(spring, t):
    """Offset from the end value, for start 0 -> end 1 with zero velocity.

    The same three cases Flutter's _SpringSolution switches on.
    """
    m = spring["mass"]
    k = spring["stiffness"]
    c = spring["damping"]
    distance = -1.0  # start - end
    velocity = 0.0
    cmk = c * c - 4.0 * m * k
    if abs(cmk) < 1e-9:
        r = -c / (2.0 * m)
        c1 = distance
        c2 = velocity - r * distance
        return (c1 + c2 * t) * math.exp(r * t)
    if cmk > 0.0:
        q = math.sqrt(cmk)
        r1 = (-c - q) / (2.0 * m)
        r2 = (-c + q) / (2.0 * m)
        c2 = (velocity - r1 * distance) / (r2 - r1)
        c1 = distance - c2
        return c1 * math.exp(r1 * t) + c2 * math.exp(r2 * t)
    w = math.sqrt(4.0 * m * k - c * c) / (2.0 * m)
    r = c / (2.0 * m)
    c1 = distance
    c2 = (velocity + r * distance) / w
    return math.exp(-r * t) * (c1 * math.cos(w * t) + c2 * math.sin(w * t))


def spring_value(spring, t):
    return 1.0 + spring_offset(spring, t)


def spring_profile(spring, limit_ms=8000):
    """When the spring is done, and how far it overshoots on the way."""
    peak, peak_ms = 1.0, 0
    t_ms = 0
    settle = limit_ms
    while t_ms <= limit_ms:
        t = t_ms / 1000.0
        v = spring_value(spring, t)
        if v > peak:
            peak, peak_ms = v, t_ms
        velocity = (spring_value(spring, t + 0.0005) - v) / 0.0005
        if abs(v - 1.0) < SPRING_TOLERANCE and abs(velocity) < SPRING_TOLERANCE:
            settle = t_ms
            break
        t_ms += 1
    return {
        "settleMs": settle,
        "peak": peak,
        "peakMs": peak_ms,
        "overshootPct": round((peak - 1.0) * 100.0, 2),
    }
