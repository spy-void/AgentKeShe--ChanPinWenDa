"""输出复核与保守回退。"""

import re

from atlas.inference import llm

from . import prompts


def review(result, q, query, context, refs, trace):
    # 对破坏性操作和定量陈述作保守检查，不允许用整机重置替代局部设置。
    risky = r"恢复出厂|出厂设置|出厂状态|初始设置|重置系统|系统重置|格式化|清空数据"
    if re.search(risky, result) and not re.search(risky, q):
        result = "\n".join(
            line for line in result.splitlines() if not re.search(risky, line)
        )
        if len(result.strip()) < 30:
            result = "未找到足够的操作依据，请核对下方原页。"
        trace.append("复核 · 操作范围")
    # 对局部重置类请求优先展示有明确动作的原句，避免推测按键组合。
    if "重置" in query and not re.search(risky, query):
        quotes = []
        for j, r in enumerate(refs, 1):
            for line in r["text"].splitlines():
                if (
                    "重置" in line
                    and not re.search(risky, line)
                    and len(line) > 6
                    and line not in quotes
                ):
                    quotes.append(line)
        if quotes and not any(
            re.search("点击|按下|长按|选择|同时按", line) for line in quotes
        ):
            result = (
                "找到相关说明，但未从这些段落确认具体按键或菜单路径。请核对原图。\n"
                + "\n".join(
                    f"「{line.strip()}」[{next(i for i, r in enumerate(refs, 1) if line in r['text'])}]"
                    for line in quotes[:4]
                )
            )
            trace.append("回退 · 直接引用操作说明")
    units = r"\d+(?:\.\d+)?\s*(?:年|个月|天|小时|分钟|秒|毫升|公斤|厘米|毫米|ghz|mhz|mah|kw|摄氏度|℃|%)"

    def unsupported(s):
        return any(
            v not in re.sub(r"\s", "", context.lower())
            for v in re.findall(units, re.sub(r"\s", "", s.lower()))
        )

    if unsupported(result):
        result = llm(prompts.VERIFY_NUMBER, context + "\n用户问题 " + query, 240)
        if unsupported(result):
            result = "本次检索未找到可靠的数值依据，请核对下方原文。"
        trace.append("复核 · 数值与单位")
    result = re.sub(
        r"\[(\d+)\]", lambda m: m[0] if 1 <= int(m[1]) <= len(refs) else "", result
    )
    return result
