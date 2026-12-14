"""本机导入工具。先在临时目录完成构建，成功后再切换知识库。"""

import argparse
import filecmp
import shutil
import tempfile
from pathlib import Path
from uuid import uuid4

from atlas import settings


def readable_name(path):
    try:
        return path.name.encode("cp437").decode("gbk")
    except UnicodeError:
        return path.name


def prepare(source, books):
    pdfs = [p for p in source.iterdir() if p.is_file() and p.suffix.lower() == ".pdf"]
    if not pdfs:
        raise ValueError("所选目录下没有 PDF。请直接选择存放 PDF 的文件夹。")
    books.mkdir(parents=True, exist_ok=True)
    for pdf in pdfs:
        dest = books / readable_name(pdf)
        if dest.exists():
            if filecmp.cmp(pdf, dest, shallow=False):
                continue
            raise ValueError(f"同名手册内容不同，请先更名后再导入：{pdf.name}")
        shutil.copyfile(pdf, dest)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("folder", type=Path)
    source = parser.parse_args().folder.resolve(strict=True)
    root = settings.ROOT
    current = settings.D
    cache = root / ".build"
    cache.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(dir=cache) as tmp:
        stage = Path(tmp) / "data"
        if (current / "books").is_dir():
            shutil.copytree(current / "books", stage / "books")
        prepare(source, stage / "books")
        settings.D = stage
        from atlas.knowledge import extract, index

        extract.main()
        index.build()
        backup = cache / ("data-backup-" + uuid4().hex[:10])
        if current.exists():
            current.rename(backup)
            print("原知识库备份", backup)
        try:
            stage.rename(current)
        except OSError:
            if backup.exists():
                backup.rename(current)
            raise
        print("导入成功，手册总数", len(list((current / "books").glob("*.pdf"))))


if __name__ == "__main__":
    main()
