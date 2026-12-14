"""产品规则以 PDF 文件名（无扩展名）为键，不依赖书单顺序。"""

import re

from atlas.settings import load

PRODUCTS = load("products.json")


def norm(s):
    return re.sub(r"[^a-z0-9一-龥]", "", s.lower())


def pattern(book):
    return PRODUCTS.get(book, {}).get("pattern") or re.escape(norm(book))


def group(book):
    return PRODUCTS.get(book, {}).get("group", book)


def resolve(q, selected, previous, books):
    """返回匹配范围；空列表表示全库，None 表示需要补充型号。"""
    if selected in books:
        return [selected]
    matched = [b for b in books if re.search(pattern(b), norm(q))]
    if matched:
        return matched
    fallback = [
        b
        for b in books
        if PRODUCTS.get(b, {}).get("fallback") and PRODUCTS[b]["fallback"] in q
    ]
    if fallback:
        return fallback
    brand = next(
        (b for b in ("华为", "大疆") if b in q or (b == "大疆" and "dji" in q.lower())),
        None,
    )
    if brand and (previous not in books or brand not in previous):
        return None
    if previous in books:
        return [b for b in books if group(b) == group(previous)]
    return []
