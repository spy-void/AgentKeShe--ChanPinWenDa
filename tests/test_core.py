"""不调用模型服务的路由、复核和配置回归。"""

import re
import unittest

from atlas.agent.review import review
from atlas.catalog import PRODUCTS, pattern, resolve
from atlas.settings import CFG


class CoreTests(unittest.TestCase):
    def setUp(self):
        self.books = sorted(PRODUCTS, reverse=True) + ["A_新增型号"]

    def test_route_independent_of_order(self):
        self.assertIn("奔图", resolve("打印机卡纸", "", "", self.books)[0])
        self.assertEqual(
            resolve("新增型号A_新增型号", "", "", self.books), ["A_新增型号"]
        )

    def test_manual_override(self):
        self.assertEqual(
            resolve("华为手表", self.books[-1], None, self.books), self.books[-1:]
        )

    def test_followup_group(self):
        m9 = resolve("问界M9", "", "", self.books)
        self.assertEqual(len(m9), 2)
        self.assertEqual(resolve("然后呢", "", "", self.books), [])
        self.assertEqual(resolve("然后呢", "", m9[0], self.books), m9)

    def test_ambiguous_brand(self):
        self.assertIsNone(resolve("大疆怎么开机", "", "", self.books))

    def test_valid_patterns(self):
        for b in PRODUCTS:
            re.compile(pattern(b))

    def test_citations(self):
        self.assertEqual(review("内容[1][3]", "", "", "", [{}], []), "内容[1]")

    def test_limits(self):
        self.assertGreaterEqual(CFG["candidates"], CFG["max_refs"])
        self.assertNotEqual(CFG["api_port"], CFG["model_port"])
