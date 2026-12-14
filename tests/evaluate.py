"""固定手册下的主题关键词召回诊断，不等价于生成答案准确率。"""

import json
from pathlib import Path

from atlas.catalog import norm
from atlas.knowledge.search import books, rows, search

cases = json.loads(Path("tests/fixtures/topics.json").read_text("utf8"))
report = []
for book, (q, t) in cases.items():
    if book not in books:
        raise ValueError(f"请更新用例中的书名 {book}")
    hits = search(q, [book], 6)
    rank = next(
        (i for i, (_, idx) in enumerate(hits, 1) if norm(t) in norm(rows[idx]["text"])),
        None,
    )
    report.append(
        {
            "book": book,
            "question": q,
            "term": t,
            "rank": rank,
            "pages": [rows[idx]["page"] for _, idx in hits],
        }
    )
    print(book[:12], rank)
Path("docs/evidence/retrieval.json").write_text(
    json.dumps(report, ensure_ascii=False, indent=2), "utf8"
)
print([sum(0 < (r["rank"] or 99) <= k for r in report) for k in [1, 3, 6]])
