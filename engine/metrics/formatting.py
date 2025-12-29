def fmt_int(x):
    try:
        x = float(x)
    except Exception:
        return "—"

    if abs(x) >= 1_000_000:
        formatted = f"{x/1_000_000:.1f}M"
        return formatted.replace(".0M", "M")

    if abs(x) >= 10_000:
        return f"{int(round(x/1_000))}K"

    if abs(x) >= 1_000:
        formatted = f"{x/1_000:.1f}K"
        return formatted.replace(".0K", "K")

    return f"{int(round(x)):,}".replace(",", " ")


def fmt_pct(x):
    if x is None:
        return "—"

    try:
        x = float(x)
    except Exception:
        return "—"

    if abs(x - round(x)) < 0.1:
        formatted = f"{int(round(x))}%"
    else:
        formatted = f"{x:.1f}%"

    if x > 0:
        formatted = "+" + formatted

    return formatted


def fmt_delta(delta):
    if delta == "—" or delta is None:
        return "—"
    try:
        delta = float(delta)
        if delta > 0:
            return f"+{fmt_int(delta)}"
        if delta < 0:
            return f"-{fmt_int(abs(delta))}"
        return "0"
    except Exception:
        return "—"
