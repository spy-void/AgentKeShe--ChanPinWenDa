"""查询和文档共用的 BGE 编码器。"""

import faiss
import numpy as np
import onnxruntime as ort
from tokenizers import Tokenizer

from atlas.settings import ROOT

tok = Tokenizer.from_file(str(ROOT / "models/tokenizer.json"))
tok.enable_padding()
tok.enable_truncation(max_length=512)
opt = ort.SessionOptions()
opt.intra_op_num_threads = 4
model = ort.InferenceSession(
    str(ROOT / "models/bge.onnx"), opt, providers=["CPUExecutionProvider"]
)


def encode(texts):
    batch = tok.encode_batch(texts)
    ids = np.array([x.ids for x in batch], np.int64)
    mask = np.array([x.attention_mask for x in batch], np.int64)
    vec = model.run(
        None,
        {
            "input_ids": ids,
            "attention_mask": mask,
            "token_type_ids": np.zeros_like(ids),
        },
    )[0][:, 0].copy()
    faiss.normalize_L2(vec)
    return vec
