"""计算逻辑单元测试：python -m unittest discover -s tests -v"""
import os, sys, unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from core.scale import gpa_point, r2
from core.calc import course_total, calc_course, summarize
from core.seed import build_seed


def mk(credit, items, included=True, locked=False, term=1, cid="X"):
    return {"id": cid, "name": cid, "credit": credit, "term": term, "category": "学科基础",
            "note": "", "included": included, "locked": locked, "items": items}


class TestScale(unittest.TestCase):
    def test_anchor_points(self):
        self.assertEqual(gpa_point(100), 4.00)
        self.assertEqual(gpa_point(60), 1.00)

    def test_below_60(self):
        self.assertEqual(gpa_point(59.9), 0.0)
        self.assertEqual(gpa_point(0), 0.0)

    def test_formula(self):
        # 4 - 3*(100-x)^2/1600
        self.assertEqual(gpa_point(90), 3.81)
        self.assertEqual(gpa_point(85), 3.58)
        self.assertEqual(gpa_point(80), 3.25)
        self.assertEqual(gpa_point(75), 2.83)
        self.assertEqual(gpa_point(70), 2.31)
        self.assertEqual(gpa_point(65), 1.70)

    def test_decimal_and_cap(self):
        self.assertEqual(gpa_point(84.6), 3.56)   # 4-3*15.4^2/1600=3.5553 -> 3.56
        self.assertEqual(gpa_point(120), 4.00)    # 超 100 按 100 算

    def test_round_half_up(self):
        self.assertEqual(r2(3.555), 3.56)


class TestCourseTotal(unittest.TestCase):
    def test_weighted(self):
        items = [{"name": "平时", "weight": 30, "score": 88},
                 {"name": "期末", "weight": 70, "score": 90}]
        self.assertEqual(course_total(items), 89.4)

    def test_renormalize_when_missing(self):
        items = [{"name": "平时", "weight": 30, "score": 88},
                 {"name": "期末", "weight": 70, "score": None}]
        self.assertEqual(course_total(items), 88.00)

    def test_nothing_scored(self):
        items = [{"name": "平时", "weight": 30, "score": None}]
        self.assertIsNone(course_total(items))


class TestCountRules(unittest.TestCase):
    def test_checked_with_score_counts(self):
        c = mk(4, [{"name": "总", "weight": 100, "score": 90}])
        r = calc_course(c)
        self.assertTrue(r["counted"])
        self.assertEqual(r["point"], 3.81)
        self.assertEqual(r["status"], "complete")

    def test_unchecked_does_not_count(self):
        c = mk(4, [{"name": "总", "weight": 100, "score": 90}], included=False)
        self.assertFalse(calc_course(c)["counted"])

    def test_checked_but_empty_does_not_count(self):
        c = mk(4, [{"name": "总", "weight": 100, "score": None}])
        self.assertFalse(calc_course(c)["counted"])

    def test_partial_is_estimate(self):
        c = mk(4, [{"name": "平时", "weight": 30, "score": 88},
                   {"name": "期末", "weight": 70, "score": None}])
        r = calc_course(c)
        self.assertEqual(r["status"], "estimate")
        self.assertEqual(r["total"], 88.0)
        self.assertEqual(r["point"], 3.73)

    def test_locked_counts_even_without_check(self):
        c = mk(4, [{"name": "总", "weight": 100, "score": 60}], included=False, locked=True)
        r = calc_course(c)
        self.assertTrue(r["counted"])
        self.assertEqual(r["status"], "locked")
        self.assertEqual(r["point"], 1.0)


class TestSummary(unittest.TestCase):
    def test_gpa_weighted_by_credit(self):
        a = mk(4, [{"name": "总", "weight": 100, "score": 90}], cid="A")   # 3.81
        b = mk(2, [{"name": "总", "weight": 100, "score": 80}], cid="B")   # 3.25
        b["term"] = 2
        s = summarize([a, b])
        expect = r2((4 * 3.81 + 2 * 3.25) / 6)   # 3.6233 -> 3.62
        self.assertEqual(s["gpa"], expect)
        self.assertEqual(s["credits"], 6.0)
        self.assertEqual(s["counted_courses"], 2)
        self.assertEqual(s["by_term"]["1"]["gpa"], 3.81)
        self.assertEqual(s["by_term"]["2"]["gpa"], 3.25)

    def test_estimate_flag(self):
        a = mk(4, [{"name": "平时", "weight": 30, "score": 88},
                   {"name": "期末", "weight": 70, "score": None}])
        self.assertTrue(summarize([a])["estimate"])


class TestSeed(unittest.TestCase):
    def test_counts(self):
        cs = build_seed()
        by_cat = {}
        for c in cs:
            by_cat.setdefault(c["category"], []).append(c)
        self.assertEqual(len(by_cat["专项基础"]), 8)
        self.assertEqual(len(by_cat["学科基础"]), 11)
        self.assertEqual(len(by_cat["专业核心"]), 8)
        self.assertEqual(len(by_cat["通识选修"]), 4)
        self.assertEqual(len(by_cat["专业选修"]), 34)

    def test_credits(self):
        cs = build_seed()
        inc = [c for c in cs if c["included"]]
        self.assertAlmostEqual(sum(c["credit"] for c in inc if c["category"] == "学科基础"), 44.0)
        self.assertAlmostEqual(sum(c["credit"] for c in inc if c["category"] == "专业核心"), 27.0)
        # 专项基础：英语 3 门 6 分 + 计算思维 3 + C语言 4 + 心理健康 2 = 15（读写/口语二选一未勾）
        self.assertAlmostEqual(sum(c["credit"] for c in inc if c["category"] == "专项基础"), 15.0)
        # 35 门默认计入（15+44+27+8=94 学分）
        self.assertAlmostEqual(sum(c["credit"] for c in inc), 94.0)

    def test_excluded_courses_not_present(self):
        names = [c["name"] for c in build_seed()]
        for bad in ["公共体育（一）", "军事技能", "国家安全教育", "军事理论", "健康标准测试（一）",
                    "职业生涯规划指导（上）", "学术英语视听", "概率论"]:
            self.assertNotIn(bad, names)
        self.assertIn("概率论强化", names)

    def test_no_duplicate_ids(self):
        ids = [c["id"] for c in build_seed()]
        self.assertEqual(len(ids), len(set(ids)))
