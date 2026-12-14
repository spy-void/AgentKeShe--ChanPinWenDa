"""llama.cpp HTTP 适配器。"""

import json
import urllib.request

from atlas.settings import MODEL_URL


def llm(system, user, n=600):
    user = user.replace("<|", "＜|")
    prompt = f"<|im_start|>system\n{system}<|im_end|>\n<|im_start|>user\n{user}<|im_end|>\n<|im_start|>assistant\n<think>\n\n</think>\n\n"
    body = json.dumps(
        {
            "prompt": prompt,
            "n_predict": n,
            "temperature": 0.1,
            "seed": 42,
            "repeat_penalty": 1.05,
            "stop": ["<|im_end|>"],
            "cache_prompt": True,
        }
    ).encode()
    req = urllib.request.Request(
        MODEL_URL + "/completion", body, {"Content-Type": "application/json"}
    )
    with urllib.request.urlopen(req, timeout=150) as f:
        res = json.load(f)
    return res["content"].strip() + (
        "（达到生成长度上限）" if res.get("stopped_limit") else ""
    )
