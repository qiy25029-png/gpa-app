"""核心计算：单科总评 -> 单科绩点 -> 学期 GPA / 总 GPA"""
from .scale import gpa_point, r2


def course_total(items):
    """按已填分项归一化算总评（2 位小数）。一个分数都没填 -> None。"""
    scored = [i for i in (items or []) if i.get("score") is not None]
    if not scored:
        return None
    w = sum(float(i.get("weight") or 0) for i in scored)
    if w <= 0:
        return None
    return r2(sum(float(i["score"]) * float(i.get("weight") or 0) for i in scored) / w)


def calc_course(c):
    """返回单门课的计算结果。"""
    items = c.get("items") or []
    total = course_total(items)
    point = gpa_point(total) if total is not None else None

    if total is None:
        status = "empty"
    elif c.get("locked"):
        status = "locked"
    elif all(i.get("score") is not None for i in items if float(i.get("weight") or 0) > 0):
        status = "complete"
    else:
        status = "estimate"

    credit = float(c.get("credit") or 0)
    # 计入 GPA 的规则：
    #   勾选了「计入」并且已经有分数  -> 计入
    #   整门课已锁定                -> 计入
    counted = point is not None and (bool(c.get("locked")) or bool(c.get("included")))
    return {
        "total": total,
        "point": point,
        "status": status,
        "counted": counted,
        "credit": credit,
        "weighted": round(credit * point, 4) if (point is not None and counted) else None,
    }


def summarize(courses):
    """总 GPA / 学期 GPA / 学分统计。"""
    counted, by_term, credits, num, locked_credits, estimate = [], {}, 0.0, 0.0, 0.0, False
    for c in courses:
        r = calc_course(c)
        if not r["counted"]:
            continue
        counted.append((c, r))
        credits += r["credit"]
        num += r["credit"] * r["point"]
        if c.get("locked"):
            locked_credits += r["credit"]
        if r["status"] == "estimate":
            estimate = True
        t = str(c.get("term"))
        d = by_term.setdefault(t, {"credits": 0.0, "num": 0.0, "courses": 0,
                                   "locked": 0.0, "estimate": False})
        d["credits"] += r["credit"]
        d["num"] += r["credit"] * r["point"]
        d["courses"] += 1
        if c.get("locked"):
            d["locked"] += r["credit"]
        if r["status"] == "estimate":
            d["estimate"] = True

    for t, d in by_term.items():
        d["gpa"] = r2(d["num"] / d["credits"]) if d["credits"] > 0 else None
        d["credits"] = r2(d["credits"])

    return {
        "gpa": r2(num / credits) if credits > 0 else None,
        "credits": r2(credits),
        "locked_credits": r2(locked_credits),
        "counted_courses": len(counted),
        "estimate": estimate,
        "by_term": by_term,
    }
