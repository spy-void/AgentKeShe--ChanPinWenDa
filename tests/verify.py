"""通过真实 HTTP 接口回放独立问题和追问，保存证据。"""

import json
import time
import urllib.request as u
from pathlib import Path

from atlas.settings import API_URL

base = API_URL
status = json.load(u.urlopen(base + "/api/status"))
assert status["ready"] and len(status["books"]) > 0
tests = [
    [
        "石头G10S Pro怎么连接手机APP？",
        "如果一直连不上，怎样重置它的网络？",
        "支持5GHz吗？",
    ],
    ["宇树G1的灵巧手总共有多少自由度？"],
    ["美的电饭煲如何预约煮饭？"],
    ["大疆Pocket 3怎样开启美颜？", "那怎么关掉？"],
    ["TP-Link路由器怎么修改管理员密码？"],
    ["联想ThinkPad的保修期是否长达100年？"],
    ["怎么设置？"],
]
log = []
for group in tests:
    h = []
    for q in group:
        t = time.time()
        req = u.Request(
            base + "/api/chat",
            json.dumps({"q": q, "history": h}).encode(),
            {"Content-Type": "application/json"},
        )
        a = json.load(u.urlopen(req, timeout=200))
        assert a["answer"]
        if a["refs"]:
            assert (
                u.urlopen(base + "/page/" + str(a["refs"][0]["id"])).read(2)
                == b"\xff\xd8"
            )
        print(
            q, round(time.time() - t, 1), a["answer"][:240], a["trace"][:1], flush=True
        )
        h.append({"q": q, "book": a["book"], "answer": a["answer"]})
        log.append(dict(q=q, seconds=round(time.time() - t, 2), **a))
        Path("docs/evidence/results.json").write_text(
            json.dumps(log, ensure_ascii=False, indent=2), "utf8"
        )
