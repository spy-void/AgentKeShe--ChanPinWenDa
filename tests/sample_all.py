"""对每份手册发起自由文本请求，并检查回传证据的范围。"""

import json
import time
import urllib.request as u
from pathlib import Path

from atlas.settings import API_URL

rows = json.loads(Path("docs/evidence/retrieval.json").read_text("utf8"))
out = []
for row in rows:
    start = time.time()
    payload = json.dumps({"book": row["book"], "q": row["question"]}).encode()
    req = u.Request(
        API_URL + "/api/chat", payload, {"Content-Type": "application/json"}
    )
    a = json.load(u.urlopen(req, timeout=180))
    assert (
        a["answer"] and a["refs"] and all(r["book"] == row["book"] for r in a["refs"])
    )
    out.append(dict(q=row["question"], seconds=round(time.time() - start, 2), **a))
    Path("docs/evidence/samples.json").write_text(
        json.dumps(out, ensure_ascii=False, indent=2), "utf8"
    )
    print(row["book"][:10], a["answer"].replace("\n", " ")[:65], flush=True)
