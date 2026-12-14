"""问答编排入口。"""

from atlas.catalog import resolve
from atlas.inference import llm
from atlas.knowledge.search import books, rows, search
from atlas.settings import CFG

from . import prompts
from .evidence import select
from .review import review


def answer(q, book="", history=None):
    history = (history or [])[-CFG["history_limit"] :]
    prev = history[-1] if history else {}
    scope = resolve(q, book, prev.get("book"), books)
    if scope is None:
        return {
            "answer": "请补充具体产品型号，或在上方选择对应手册。",
            "refs": [],
            "book": "",
            "trace": ["同品牌多个型号"],
        }
    if scope and prev.get("book") not in scope:
        history = []
    past = "\n".join("问 " + h["q"][:160] + " 答 " + h["answer"][:320] for h in history)
    trace = []
    query = q
    if history and (not scope or prev.get("book") in scope):
        query = llm(prompts.REWRITE, past + "\n最后一句 " + q, 90)
        trace.append("追问改写 · " + query)
    hits = search(query, scope, CFG["candidates"])
    if not scope:
        if hits[0][0] < CFG["clarify_threshold"] or (
            len({rows[i]["book"] for _, i in hits[:3]}) > 1
            and hits[0][0] - hits[1][0] < CFG["ambiguity_gap"]
        ):
            return {
                "answer": "请先选择产品或补充型号和功能名称，以便定位到正确的手册。",
                "refs": [],
                "book": "",
                "trace": ["多个候选或证据不足"],
            }
        scope = [rows[hits[0][1]]["book"]]
        hits = search(query, scope, CFG["candidates"])
    trace.append("混合检索 · " + " / ".join(scope))
    refs = select(query, scope, hits, trace)
    context = "\n".join(
        f"[{j}] {r['book']} PDF第{r['page']}页 {r['section']}\n{r['text']}"
        for j, r in enumerate(refs, 1)
    )
    result = llm(
        prompts.ANSWER,
        f"历史\n{past}\n证据\n{context}\n检索主题 {query}\n最新问题 {q}",
        720,
    )
    result = review(result, q, query, context, refs, trace)
    return {
        "answer": result,
        "refs": refs,
        "book": refs[0]["book"],
        "trace": trace + ["Qwen3-4B · 依据 " + str(len(refs)) + " 个片段作答"],
    }
