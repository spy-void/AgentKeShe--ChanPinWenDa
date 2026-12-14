"""仅监听回环地址的本地 API。"""

import json
import threading
import urllib.parse
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import pymupdf

from atlas.agent.workflow import answer
from atlas.knowledge.search import books, rows
from atlas.settings import CFG, MODEL_URL, WEB, D

lock = threading.Lock()
pdf_lock = threading.Lock()


class Handler(BaseHTTPRequestHandler):
    def send(self, data, kind="application/json", code=200):
        if kind == "application/json":
            data = json.dumps(data, ensure_ascii=False).encode()
        self.send_response(code)
        self.send_header("Content-Type", kind)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("X-Content-Type-Options", "nosniff")
        self.end_headers()
        try:
            self.wfile.write(data)
        except ConnectionError:
            pass

    def do_GET(self):
        path = urllib.parse.urlsplit(self.path).path
        assets = {
            "/": ("index.html", "text/html"),
            "/app.js": ("app.js", "text/javascript"),
            "/style.css": ("style.css", "text/css"),
        }
        if path in assets:
            filename, mime = assets[path]
            return self.send((WEB / filename).read_bytes(), mime + ";charset=utf-8")
        if path == "/api/status":
            try:
                ok = (
                    urllib.request.urlopen(MODEL_URL + "/health", timeout=2).status
                    == 200
                )
            except OSError:
                ok = False
            return self.send(
                {
                    "books": books,
                    "chunks": len(rows),
                    "ready": ok,
                    "history_limit": CFG["history_limit"],
                }
            )
        if (
            path.startswith("/page/")
            and path[6:].isdigit()
            and int(path[6:]) < len(rows)
        ):
            row = rows[int(path[6:])]
            with pdf_lock, pymupdf.open(D / "books" / (row["book"] + ".pdf")) as doc:
                page = doc[row["page"] - 1]
                z = 1800 / max(page.rect.width, page.rect.height)
                img = page.get_pixmap(matrix=pymupdf.Matrix(z, z)).tobytes(
                    "jpeg", jpg_quality=88
                )
            return self.send(img, "image/jpeg")
        self.send_error(404)

    def do_POST(self):
        if (
            self.path != "/api/chat"
            or self.headers.get_content_type() != "application/json"
        ):
            return self.send_error(400)
        try:
            n = int(self.headers.get("Content-Length", 0))
            if not 0 < n <= 64000:
                raise ValueError
            obj = json.loads(self.rfile.read(n))
            q = obj["q"].strip()
            if not 0 < len(q) <= 500 or (obj.get("book") and obj["book"] not in books):
                raise ValueError
            with lock:
                reply = answer(q, obj.get("book"), obj.get("history"))
        except (KeyError, ValueError, TypeError, AttributeError, IndexError):
            return self.send({"error": "请检查输入，问题限 1 至 500 字。"}, code=400)
        except OSError:
            return self.send(
                {"error": "推理服务未就绪，请检查模型端口或稍后再试。"}, code=503
            )
        self.send(reply)


if __name__ == "__main__":
    ThreadingHTTPServer(("127.0.0.1", CFG["api_port"]), Handler).serve_forever()
