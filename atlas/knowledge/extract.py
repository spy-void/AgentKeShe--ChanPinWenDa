"""仅处理 data/books 中明确放入的 PDF。"""

import json
import re

import numpy as np
import pymupdf as pdf
from rapidocr_onnxruntime import RapidOCR

from atlas.settings import D


def main():
    out = D
    books = D / "books"
    if not any(books.glob("*.pdf")):
        raise FileNotFoundError(books)
    ocr = RapidOCR(intra_op_num_threads=4, inter_op_num_threads=1)
    with open(out / "pages.tmp", "w", encoding="utf8") as stream:
        for path in sorted(books.glob("*.pdf")):
            with pdf.open(path) as doc:
                toc = doc.get_toc()
                print(path.name, len(doc), flush=True)
                for i, page in enumerate(doc, 1):
                    s = page.get_text().strip()
                    scanned = len(re.sub(r"\s", "", s)) < 38 or "OPPO" in path.name
                    if scanned:
                        pix = page.get_pixmap(
                            matrix=pdf.Matrix(
                                *(2 * [1900 / max(page.rect.width, page.rect.height)])
                            ),
                            colorspace=pdf.csRGB,
                        )
                        im = np.frombuffer(pix.samples, np.uint8).reshape(
                            pix.height, pix.width, 3
                        )
                        lines, _ = ocr(im[:, :, ::-1].copy())
                        t = "\n".join(line[1] for line in lines or [])
                        if len(t) > len(s):
                            s = t
                    section = next(
                        (title for _, title, n in reversed(toc) if 0 < n <= i), ""
                    )
                    print(
                        json.dumps(
                            {
                                "book": path.stem,
                                "page": i,
                                "section": section,
                                "text": s,
                                "scan": scanned,
                            },
                            ensure_ascii=False,
                        ),
                        file=stream,
                        flush=True,
                    )
    (D / "pages.tmp").replace(D / "pages.jsonl")


if __name__ == "__main__":
    main()
