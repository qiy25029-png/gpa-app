"""把前端传来的课程补丁整理成干净的数据结构。"""


def _num(v, lo=0.0, hi=100.0):
    if v is None or v == "":
        return None
    try:
        x = float(v)
    except (TypeError, ValueError):
        return None
    return max(lo, min(hi, x))


def norm_item(i):
    return {
        "name": str(i.get("name") or "分项")[:20],
        "weight": _num(i.get("weight"), 0.0, 1000.0) or 0.0,
        "score": _num(i.get("score")),
        "confirmed": bool(i.get("confirmed")),
    }


def norm_items(items):
    return [norm_item(i) for i in (items or [])][:20]
