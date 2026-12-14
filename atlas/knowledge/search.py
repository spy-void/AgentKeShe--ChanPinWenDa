"""FAISS 召回与关键词加权。"""

import json
import math
import re
from collections import Counter

import faiss
import numpy as np

from atlas.catalog import norm, pattern
from atlas.settings import CFG, D

from .embedding import encode

rows = json.loads((D / "chunks.json").read_text("utf8"))
books = sorted({r["book"] for r in rows})
db = faiss.deserialize_index(
    np.frombuffer((D / "manual.faiss").read_bytes(), dtype=np.uint8)
)
if db.ntotal != len(rows) or not rows:
    raise ValueError("向量数量与元数据不匹配")


def terms(s):
    s = norm(s)
    return Counter(
        [s[i : i + 2] for i in range(len(s) - 1)] + re.findall("[a-z0-9]{2,}", s)
    )


corpus = [terms(r["section"] + r["text"]) for r in rows]
df = Counter(t for c in corpus for t in c)


def search(q, scope, k=6):
    if scope:
        key = norm(q)
        for b in scope:
            for word in sorted(b.lower().split("_"), key=len, reverse=True):
                key = key.replace(norm(word), "")
            key = re.sub(pattern(b), "", key)
        key = re.sub(
            "怎样|如何|怎么|请问|是否|可以|能够|它的|这个|我的|我要|想要", "", key
        )
        if len(key) >= 2:
            q = key
    sims, idx = db.search(encode([q]), db.ntotal)
    weights = {t: math.log(1 + len(rows) / (1 + df[t])) for t in terms(q) if df[t]}
    ranked = []
    for sim, i in zip(sims[0], idx[0]):
        r = rows[i]
        if scope and r["book"] not in scope:
            continue
        c = corpus[i]
        lex = sum(
            w * min(1.3, c[t] * 2.2 / (c[t] + 0.5 + 0.003 * len(c)))
            for t, w in weights.items()
        ) / (sum(weights.values()) or 1)
        score = (
            float(sim)
            + CFG["lexical_weight"] * lex
            - 0.17 * bool(re.search(r"\.{5}|…{3}|目\s*录", r["text"][:140]))
        )
        ranked.append((score, int(i)))
    return sorted(ranked, reverse=True)[:k]
