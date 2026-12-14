"""从明确的交付目录生成可校验、可直接解压的 ZIP。"""

import argparse
import hashlib
import json
import zipfile

from atlas.settings import CFG, ROOT

DEST = ROOT / "delivery"
NAMES = {
    "source": "小组成员姓名_源码与说明书.zip",
    "resources": "Atlas-离线资源.zip",
    "full": "Atlas-完整离线版.zip",
}
CODE = [
    "README.md",
    "requirements.txt",
    "start.cmd",
    "stop.cmd",
    "pack.cmd",
    "import.cmd",
    "docs/测试摘要.json",
    "package.json",
    ".gitignore",
    "data/chunks.json",
    "data/manual.faiss",
    "data/pages.jsonl",
    "docs/资源清单.json",
    "docs/用户使用说明书.docx",
    "docs/组员分工.md",
    "docs/架构图册.html",
    "docs/架构与流程.md",
]
PATTERNS = [
    "atlas/**/*.py",
    "config/*.json",
    "web/*.html",
    "web/*.css",
    "web/*.js",
    "scripts/*.py",
    "scripts/*.ps1",
    "scripts/*.cjs",
    "tests/*.py",
    "tests/*.cjs",
    "tests/fixtures/*.json",
    "docs/assets/*.png",
    "docs/evidence/*.json",
]
ASSETS = [
    "runtime/**/*",
    "vulkan/**/*",
    "models/*.onnx",
    "models/*.gguf",
    "models/tokenizer.json",
    "data/books/*.pdf",
]


def collect(patterns):
    return {
        p
        for pattern in patterns
        for p in ROOT.glob(pattern)
        if p.is_file()
        and not p.is_symlink()
        and "__pycache__" not in p.parts
        and p.suffix != ".pyc"
    }


def sha(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def validate():
    mandatory = [
        "runtime/python.exe",
        "vulkan/llama-server.exe",
        CFG["model_file"],
        "models/tokenizer.json",
        "models/bge.onnx",
        "atlas/api.py",
        "web/index.html",
        "config/settings.json",
        "config/products.json",
    ]
    for name in mandatory + CODE:
        if name == "docs/资源清单.json":
            continue
        if not (ROOT / name).is_file():
            raise FileNotFoundError(name)
    rows = json.loads((ROOT / "data/chunks.json").read_text("utf8"))
    books = {p.stem for p in (ROOT / "data/books").glob("*.pdf")}
    if not rows or books != {r["book"] for r in rows}:
        raise ValueError("请检查手册与索引书单")
    import faiss
    import numpy as np

    index = faiss.deserialize_index(
        np.frombuffer((ROOT / "data/manual.faiss").read_bytes(), dtype=np.uint8)
    )
    if index.ntotal != len(rows):
        raise ValueError("索引与片段数量不一致")
    resources = collect(
        [
            "models/*.gguf",
            "models/*.onnx",
            "models/tokenizer.json",
            "data/books/*.pdf",
            "vulkan/llama-server.exe",
            "data/manual.faiss",
            "data/chunks.json",
        ]
    )
    manifest = {p.relative_to(ROOT).as_posix(): sha(p) for p in sorted(resources)}
    (ROOT / "docs/资源清单.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2), "utf8"
    )


def build(kind):
    files = set()
    if kind != "resources":
        files.update(ROOT / n for n in CODE)
        files.update(collect(PATTERNS))
    if kind != "source":
        files.update(collect(ASSETS))
    target = DEST / NAMES[kind]
    tmp = target.with_suffix(".zip.tmp")
    with zipfile.ZipFile(tmp, "w", allowZip64=True) as z:
        for p in sorted(files):
            path = p.relative_to(ROOT).as_posix()
            compression = (
                zipfile.ZIP_DEFLATED
                if p.suffix
                in {
                    ".js",
                    ".html",
                    ".json",
                    ".jsonl",
                    ".py",
                    ".md",
                    ".css",
                    ".ps1",
                    ".cjs",
                }
                else zipfile.ZIP_STORED
            )
            z.write(p, path, compress_type=compression)
    with zipfile.ZipFile(tmp) as z:
        bad = z.testzip()
        if bad:
            raise ValueError("CRC 校验失败 " + bad)
    tmp.replace(target)
    print(target.name, len(files), target.stat().st_size, flush=True)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("kind", nargs="?", default="full", choices=[*NAMES, "all"])
    kind = parser.parse_args().kind
    DEST.mkdir(exist_ok=True)
    validate()
    for key in NAMES if kind == "all" else [kind]:
        build(key)
    (DEST / "SHA256SUMS.txt").write_text(
        "".join(
            f"{sha(p)}  {p.name}\n"
            for p in sorted(DEST.glob("*.zip"))
            if p.name in NAMES.values()
        ),
        "utf8",
    )


if __name__ == "__main__":
    main()
