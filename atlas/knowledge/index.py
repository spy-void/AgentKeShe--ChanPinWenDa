"""分段和 FAISS 索引构建。"""

import json
import re

import faiss

from atlas.settings import D

from .embedding import encode


def chunks(page):
    text = re.sub(r"[ \t\u3000]+", " ", page.pop("text")).strip()
    text = re.sub(r"(?<=[\u4e00-\u9fff])\n(?=[\u4e00-\u9fff]{7})", "", text)
    start = 0
    while start < len(text):
        end = start + 425
        if end < len(text):
            pos = max(text.rfind(mark, start + 290, end) for mark in "。\n！？")
            if pos > 0:
                end = pos + 1
        yield dict(page, text=text[start:end])
        if end >= len(text):
            break
        start = end - 70


def build():
    rows = [
        c
        for line in (D / "pages.jsonl").read_text("utf8").splitlines()
        for c in chunks(json.loads(line))
    ]
    expected = {p.stem for p in (D / "books").glob("*.pdf")}
    if not rows or expected != {r["book"] for r in rows}:
        raise ValueError("PDF 和文本书单不同，请先重新抽取并检查空书")
    db = faiss.IndexFlatIP(512)
    for i in range(0, len(rows), 12):
        db.add(encode([r["section"][:40] + " " + r["text"] for r in rows[i : i + 12]]))
        if i % 120 == 0:
            print(i, len(rows), flush=True)
    (D / "manual.faiss").write_bytes(faiss.serialize_index(db).tobytes())
    (D / "chunks.json").write_text(json.dumps(rows, ensure_ascii=False), "utf8")
    print("indexed", db.ntotal)


if __name__ == "__main__":
    build()
