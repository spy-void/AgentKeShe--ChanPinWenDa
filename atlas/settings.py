"""各层共享的路径与配置，独立于调用目录。"""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
D = ROOT / "data"
WEB = ROOT / "web"


def load(name):
    return json.loads((ROOT / "config" / name).read_text("utf-8-sig"))


CFG = load("settings.json")
MODEL_URL = f"http://127.0.0.1:{CFG['model_port']}"
API_URL = f"http://127.0.0.1:{CFG['api_port']}"

for key in ("history_limit", "candidates", "max_refs", "per_page"):
    if not isinstance(CFG[key], int) or CFG[key] < 1:
        raise ValueError(f"{key} 必须是正整数")
if CFG["candidates"] < CFG["max_refs"]:
    raise ValueError("candidates 不能小于 max_refs")
