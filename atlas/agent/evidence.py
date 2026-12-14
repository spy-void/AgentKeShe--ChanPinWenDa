"""扩展检索、融合和证据选择。"""

from atlas.inference import llm
from atlas.knowledge.search import rows, search
from atlas.settings import CFG

from . import prompts


def select(query, scope, hits, trace):
    if hits[0][0] < CFG["expand_threshold"] or len(query) < 10:
        extra = llm(prompts.EXPAND, query, 42)
        trace.append("扩展检索 · " + extra)
        bonus = {i: s for s, i in search(extra, scope, CFG["candidates"])}
        scores = {i: s for s, i in hits}
        hits = sorted(
            [
                (
                    max(scores.get(i, 0), 0.85 * bonus.get(i, 0))
                    + 0.05 * (i in bonus and i in scores),
                    i,
                )
                for i in scores.keys() | bonus.keys()
            ],
            reverse=True,
        )
    refs = []
    for score, i in hits:
        r = rows[i]
        if (
            sum(x["page"] == r["page"] and x["book"] == r["book"] for x in refs)
            >= CFG["per_page"]
        ):
            continue
        refs.append(dict(r, id=i, score=round(score, 3)))
        if len(refs) == CFG["max_refs"]:
            break
    return refs
