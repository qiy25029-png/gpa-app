"""绩点换算（按学校规则）

单科课程学分绩点 = 4 - 3 * (100 - x)^2 / 1600   (60 <= x <= 100)
x < 60  -> 0
x = 100 -> 4.00, x = 60 -> 1.00
单科绩点保留 2 位小数（四舍五入）后再参与 GPA 加权。
"""
from decimal import Decimal, ROUND_HALF_UP


def r2(v):
    """四舍五入到 2 位小数（不用 Python 的银行家舍入）。"""
    return float(Decimal(repr(float(v))).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))


def gpa_point(score):
    """由单科总评分数得到单科绩点（2 位小数）。score 为 None 时返回 None。"""
    if score is None:
        return None
    s = min(float(score), 100.0)
    if s < 60:
        return 0.0
    p = 4 - 3 * (100 - s) ** 2 / 1600
    return r2(p + 1e-12)
