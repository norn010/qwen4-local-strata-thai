"""Wisp Thai head for a GGUF whose output.weight is Q6_K (the GSQ-RCO builds).

Same CLI as build_wisp_head.py. A Q6_K head is dequantized with Strata's own tools/strata_quants.py, then the
normal builder patches it and writes the Q8_0 head as usual.

usage: python build_head_q6k.py --strata D:\\AI\\qwen4unc\\strata --activations qwen4_thai_activations.gguf \
           --src trunk40.gguf --out wisp_head.gguf
"""
import importlib.util
import os
import sys

import numpy as np

strata = sys.argv[sys.argv.index('--strata') + 1]
del sys.argv[sys.argv.index('--strata'):sys.argv.index('--strata') + 2]
sys.path.insert(0, os.path.join(strata, 'tools'))
import strata_quants  # noqa: E402

spec = importlib.util.spec_from_file_location('wisp', os.path.join(os.path.dirname(__file__), 'build_wisp_head.py'))
wisp = importlib.util.module_from_spec(spec)
spec.loader.exec_module(wisp)
_q8 = wisp.read_q8_0_tensor
Q6_K = 14


def read_any(gf, name):
    shape, type_id, offset = gf.tensors[name]
    if type_id != Q6_K:
        return _q8(gf, name)
    cols, rows = shape[0], shape[1]
    row_bytes = cols // 256 * 210  # Q6_K: 210 bytes per 256 values
    with open(gf.path, 'rb') as f:
        f.seek(gf.data_start + offset)
        raw = np.frombuffer(f.read(rows * row_bytes), dtype=np.uint8).reshape(rows, row_bytes)
    return strata_quants.dequantize(raw, 'Q6_K')


wisp.read_q8_0_tensor = read_any
wisp.main()
