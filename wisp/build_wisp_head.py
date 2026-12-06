"""Self-contained Python/NumPy port of centillex/Qwen4-35B-A3B-TH-GGUF qwen4_thai_fix.wisp (v3.3).

Solves the Rank-3 Ridge Thai-context detector on hidden-state activations and merges the
anti-Hanzi-leak delta directly into Qwen4's Q8_0 `output.weight` head (~540 MiB standalone GGUF v3),
preserving all non-tokenizer `qwen4exp.*` metadata KVs so Strata can mount it immediately via:
    strata.exe --native-head-gguf wisp_thai_head_q8_0.gguf

Zero Rust compiler required, zero 32 GB full-GGUF rewrite required, zero extra pip packages
beyond NumPy.

Upstream credit:
  - Calibration activations & Wisp v3.3 algorithm: centillex/Qwen4-35B-A3B-TH-GGUF
  - Model weights: bartowski/OpenUncensored_Qwen4-35B-A3B-Uncensored-GGUF (IQ4_XS)

Usage:
    python wisp/build_wisp_head.py \\
        --activations D:\\AI\\qwen4unc\\wisp\\qwen4_thai_activations.gguf \\
        --src         D:\\AI\\qwen4unc\\strata_iq4xs\\qwen4-iq4xs-trunk40.gguf \\
        --out         D:\\AI\\qwen4unc\\strata_iq4xs\\wisp_thai_head_q8_0.gguf
"""
import argparse
import math
import pathlib
import struct
import time
import numpy as np


GGUF_MAGIC = 0x46554747  # b"GGUF"
_SCALAR_SIZES = {
    0: 1,  # u8
    1: 1,  # i8
    2: 2,  # u16
    3: 2,  # i16
    4: 4,  # u32
    5: 4,  # i32
    6: 4,  # f32
    7: 1,  # bool
    10: 8,  # u64
    11: 8,  # i64
    12: 8,  # f64
}
_SCALAR_FMTS = {
    0: "<B", 1: "<b", 2: "<H", 3: "<h", 4: "<I", 5: "<i",
    6: "<f", 7: "<?", 10: "<Q", 11: "<q", 12: "<d",
}


class MinimalGGUF:
    """Minimal zero-dependency GGUF v3 reader that also preserves raw non-tokenizer KV blobs."""

    def __init__(self, path: pathlib.Path, keep_raw_kvs: bool = False):
        self.path = pathlib.Path(path)
        self.metadata: dict = {}
        self.raw_non_tok_kvs: list[bytes] = []
        self.tensors: dict[str, tuple[list[int], int, int]] = {}  # name -> (shape, type_id, offset)
        self.alignment = 32

        with open(self.path, "rb") as f:
            magic, version, n_tensors, n_kv = struct.unpack("<IIQQ", f.read(24))
            if magic != GGUF_MAGIC or version != 3:
                raise ValueError(f"{self.path}: expected GGUF v3, got magic={magic:#x} v={version}")

            for _ in range(n_kv):
                kv_start = f.tell()
                key = self._read_str(f)
                vtype = struct.unpack("<I", f.read(4))[0]
                need_decode = key in ("general.alignment", "tokenizer.ggml.tokens", "tokenizer.ggml.token_type")
                if need_decode:
                    val = self._read_val(f, vtype)
                    self.metadata[key] = val
                else:
                    self._skip_val(f, vtype)
                kv_end = f.tell()
                if keep_raw_kvs and not key.startswith("tokenizer."):
                    f.seek(kv_start)
                    self.raw_non_tok_kvs.append(f.read(kv_end - kv_start))

            if "general.alignment" in self.metadata:
                self.alignment = int(self.metadata["general.alignment"])

            for _ in range(n_tensors):
                name = self._read_str(f)
                n_dims = struct.unpack("<I", f.read(4))[0]
                shape = list(struct.unpack(f"<{n_dims}Q", f.read(8 * n_dims)))
                type_id, offset = struct.unpack("<IQ", f.read(12))
                self.tensors[name] = (shape, type_id, offset)

            pos = f.tell()
            self.data_start = (pos + self.alignment - 1) // self.alignment * self.alignment

    @staticmethod
    def _read_str(f) -> str:
        n = struct.unpack("<Q", f.read(8))[0]
        return f.read(n).decode("utf-8", errors="surrogateescape")

    @classmethod
    def _read_val(cls, f, vtype: int):
        if vtype == 8:
            return cls._read_str(f)
        if vtype == 9:
            elem_type, count = struct.unpack("<IQ", f.read(12))
            if elem_type in _SCALAR_SIZES:
                fmt = _SCALAR_FMTS[elem_type]
                return list(struct.unpack("<" + fmt[1:] * count, f.read(_SCALAR_SIZES[elem_type] * count)))
            return [cls._read_val(f, elem_type) for _ in range(count)]
        return struct.unpack(_SCALAR_FMTS[vtype], f.read(_SCALAR_SIZES[vtype]))[0]

    @classmethod
    def _skip_val(cls, f, vtype: int) -> None:
        if vtype == 8:
            n = struct.unpack("<Q", f.read(8))[0]
            f.seek(n, 1)
        elif vtype == 9:
            elem_type, count = struct.unpack("<IQ", f.read(12))
            if elem_type in _SCALAR_SIZES:
                f.seek(_SCALAR_SIZES[elem_type] * count, 1)
            else:
                for _ in range(count):
                    cls._skip_val(f, elem_type)
        else:
            f.seek(_SCALAR_SIZES[vtype], 1)


def read_f32_tensor(gf: MinimalGGUF, name: str) -> np.ndarray:
    shape, type_id, offset = gf.tensors[name]
    assert type_id == 0, f"Expected F32 (0) for {name}, got type {type_id}"
    cols, rows = shape[0], shape[1]
    with open(gf.path, "rb") as f:
        f.seek(gf.data_start + offset)
        return np.frombuffer(f.read(rows * cols * 4), dtype=np.float32).reshape(rows, cols).copy()


def read_q8_0_tensor(gf: MinimalGGUF, name: str) -> np.ndarray:
    shape, type_id, offset = gf.tensors[name]
    assert type_id == 8, f"Expected Q8_0 (8) for {name}, got type {type_id}"
    cols, rows = shape[0], shape[1]
    assert cols % 32 == 0
    n_blocks = (rows * cols) // 32
    with open(gf.path, "rb") as f:
        f.seek(gf.data_start + offset)
        raw = np.frombuffer(f.read(n_blocks * 34), dtype=np.uint8).reshape(n_blocks, 34)
    scales = raw[:, :2].copy().view(np.float16).astype(np.float32)
    qs = raw[:, 2:].view(np.int8).astype(np.float32)
    return (qs * scales).reshape(rows, cols)


def quantize_q8_0(w: np.ndarray) -> bytes:
    rows, cols = w.shape
    assert cols % 32 == 0
    n_blocks = (rows * cols) // 32
    blocks = w.astype(np.float32, copy=False).reshape(n_blocks, 32)
    amax = np.max(np.abs(blocks), axis=1, keepdims=True)
    d = amax / 127.0
    inv_d = np.where(d > 0.0, 1.0 / d, 0.0)
    qs = np.clip(np.round(blocks * inv_d), -127, 127).astype(np.int8)
    d_f16 = d.astype(np.float16)
    out = np.empty((n_blocks, 34), dtype=np.uint8)
    out[:, :2] = d_f16.view(np.uint8)
    out[:, 2:] = qs.view(np.uint8)
    return out.tobytes()


def solve_ridge_detector(act_path: pathlib.Path, lam: float) -> np.ndarray:
    gf = MinimalGGUF(act_path)
    H_prose = read_f32_tensor(gf, "th_prose").astype(np.float64)
    H_post = read_f32_tensor(gf, "th_post_think").astype(np.float64)
    H_bi = read_f32_tensor(gf, "bilingual_open").astype(np.float64)
    H_ctrl = read_f32_tensor(gf, "controls").astype(np.float64)

    n0, d = H_prose.shape
    n1, nb, nc = H_post.shape[0], H_bi.shape[0], H_ctrl.shape[0]
    assert H_post.shape[1] == d and H_bi.shape[1] == d and H_ctrl.shape[1] == d

    w0, w1, wb, wc = 1.0, 1.3, 4.5, 6.0
    rhs_th = H_prose.sum(axis=0) * w0 + H_post.sum(axis=0) * w1
    rhs_cot = H_post.sum(axis=0) * w1

    Hw_strict = np.vstack([H_prose * math.sqrt(w0), H_post * math.sqrt(w1), H_ctrl * math.sqrt(wc)])
    Gram_strict = Hw_strict.T @ Hw_strict + lam * np.eye(d, dtype=np.float64)
    a0_T = np.linalg.solve(Gram_strict, rhs_th)

    Hw_bi = np.vstack([H_prose * math.sqrt(w0), H_post * math.sqrt(w1), H_bi * math.sqrt(wb), H_ctrl * math.sqrt(wc)])
    Gram_bi = Hw_bi.T @ Hw_bi + lam * np.eye(d, dtype=np.float64)
    a12_T = np.linalg.solve(Gram_bi, np.column_stack([rhs_th, rhs_cot]))

    A_T = np.column_stack([a0_T, a12_T])
    A = A_T.T  # [3, 2048]

    H_raw = np.vstack([H_prose, H_post, H_bi, H_ctrl])
    P = H_raw @ A_T
    s_prose = float(P[:n0, 0].mean())
    s_bi = float(P[n0 + n1 : n0 + n1 + nb, 0].mean())
    s_ctrl = float(np.abs(P[n0 + n1 + nb :, 0]).mean())

    b_prose = float(P[:n0, 1].mean())
    b_post = float(P[n0 : n0 + n1, 1].mean())
    b_open = float(np.abs(P[n0 + n1 : n0 + n1 + nb, 1]).mean())
    b_ctrl = float(np.abs(P[n0 + n1 + nb :, 1]).mean())

    print(f"Solved Rank-3 A {A.shape} (lambda={lam:g}):", flush=True)
    print(f"  ch0 (strict)  : prose={s_prose:.4f}, bi_open={s_bi:.4f}, ctrl_MAE={s_ctrl:.4f}, ||a0||={np.linalg.norm(A[0]):.5f}", flush=True)
    print(f"  ch1 (bi-aware): prose={b_prose:.4f}, post={b_post:.4f}, bi_open_MAE={b_open:.4f}, ctrl_MAE={b_ctrl:.4f}, ||a1||={np.linalg.norm(A[1]):.5f}", flush=True)

    assert s_prose > 0.85 and s_ctrl < 0.08, "Strict channel failed calibration gates"
    assert b_prose > 0.85 and b_open < 0.15 and b_ctrl < 0.08, "Bilingual-aware channel failed calibration gates"
    return A


def is_han_cp(cp: int) -> bool:
    return (
        (19968 <= cp <= 40959)
        or (13312 <= cp <= 19903)
        or (131072 <= cp <= 195103)
        or (63744 <= cp <= 64255)
        or (11904 <= cp <= 12287)
    )


def is_hard_foreign_cp(cp: int) -> bool:
    return (
        (1024 <= cp <= 1423 and cp != 1417)
        or (1425 <= cp <= 3572)
        or (3712 <= cp <= 4351)
        or (4608 <= cp <= 6143)
        or (43072 <= cp <= 44031)
        or (64285 <= cp <= 65023)
        or (65136 <= cp <= 65278)
    )


def is_bi_foreign_cp(cp: int) -> bool:
    return (
        (192 <= cp <= 687 and cp != 215 and cp != 247)
        or cp in (170, 186, 711)
        or (768 <= cp <= 879)
        or (4352 <= cp <= 4607)
        or (7680 <= cp <= 7935)
        or cp == 12293
        or (12352 <= cp <= 12799 and cp != 12444 and cp != 12539)
        or (40960 <= cp <= 42191)
        or (44032 <= cp <= 55215)
        or (65313 <= cp <= 65338)
        or (65345 <= cp <= 65370)
        or (65382 <= cp <= 65500)
    )


def is_ws_byte(b: int) -> bool:
    return b in (32, 9, 10, 13)


def build_thai_mask(tokens, tok_types, w_norms: np.ndarray) -> np.ndarray:
    gpt2 = (
        "ĀāĂăĄąĆćĈĉĊċČčĎďĐđĒēĔĕĖėĘęĚěĜĝĞğĠ!\"#$%&'()*+,-./0123456789:;<=>?@"
        "ABCDEFGHIJKLMNOPQRSTUVWXYZ[\\]^_`abcdefghijklmnopqrstuvwxyz{|}~"
        "ġĢģĤĥĦħĨĩĪīĬĭĮįİıĲĳĴĵĶķĸĹĺĻļĽľĿŀŁł¡¢£¤¥¦§¨©ª«¬Ń®¯°±²³´µ¶·¸¹º»¼½¾¿"
        "ÀÁÂÃÄÅÆÇÈÉÊËÌÍÎÏÐÑÒÓÔÕÖ×ØÙÚÛÜÝÞßàáâãäåæçèéêëìíîïðñòóôõö÷øùúûüýþÿ"
    )
    assert len(gpt2) == 256
    bmap = {ch: idx for idx, ch in enumerate(gpt2)}

    sea_ascii = {
        "trong", "nhung", "duoc", "khong", "nhieu", "nguoi", "cung", "hoac",
        "viec", "theo", "giup", "phan", "chinh", "nhu", "nay", "voi",
        "cac", "mot", "cua", "khi", "hay", "tren", "duoi", "giua", "bang", "chua",
        "ngay", "von", "nam", "nha", "con", "anh", "chi", "vat",
        "tempat", "salah", "dalam", "untuk", "dengan", "adalah", "tidak", "bukan",
        "lebih", "dapat", "akan", "juga", "dari", "pada", "atau", "oleh", "serta",
        "bahwa", "karena", "sebagai", "kepada", "antara", "seperti", "masih", "sudah", "belum", "harus",
    }
    en_starters = {
        "the", "under", "when", "where", "what", "which", "while", "with", "within",
        "without", "for", "from", "into", "over", "after", "before", "between",
        "through", "during", "beneath", "behind", "beyond", "once", "even", "though",
        "although", "however", "moreover", "walking", "arriving", "joining", "stepping",
        "looking", "standing", "offering", "such", "this", "that", "these", "those",
        "there", "here", "each", "every", "another", "other", "both", "most", "many",
        "some", "as", "to", "of", "in", "on", "at", "by", "or", "and", "but", "yet", "if",
    }
    bare_1char_block = {"b", "d", "g", "h", "j", "l", "u", "v", "w", "z"}
    tech_allow = {
        "http", "https", "json", "html", "css", "sql", "api", "cpu", "gpu", "ram",
        "ssd", "nvme", "usb", "tcp", "udp", "ssh", "cli", "sdk", "url", "utf", "pdf",
        "csv", "git", "km", "ms", "kg", "mg", "ml", "gb", "tb", "mb", "kb", "hz", "ghz",
        "kwh", "mah", "ph", "kj", "mol", "ios", "macos",
    }
    caps_bare_allow = {
        "ai", "pdpa", "gdp", "sme", "smes", "ev", "hev", "phev", "bts",
        "mrt", "iot", "it", "ui", "ux", "pr", "hr", "ceo", "kpi", "okr", "roi", "vat",
        "npv", "irr", "roe", "roa", "esg", "fdi", "eec", "dna", "rna", "mrna",
    }
    camel_allow = {
        "kWh", "ĠkWh", "mAh", "ĠmAh", "kJ", "ĠkJ", "pH", "ĠpH", "mRNA", "ĠmRNA",
        "iOS", "ĠiOS", "macOS", "ĠmacOS", "GitHub", "ĠGitHub", "YouTube", "ĠYouTube",
        "JavaScript", "ĠJavaScript", "TypeScript", "ĠTypeScript", "PostgreSQL", "ĠPostgreSQL",
        "MySQL", "ĠMySQL", "MongoDB", "ĠMongoDB", "FastAPI", "ĠFastAPI", "GraphQL", "ĠGraphQL",
        "WebSocket", "ĠWebSocket", "PyTorch", "ĠPyTorch", "OpenAI", "ĠOpenAI",
    }
    cot_guard = {
        "<think>", "Thinking", "ĠThinking", "Process", "ĠProcess",
        "Let", "ĠLet", "Okay", "ĠOkay", "Step", "ĠStep", "Analysis", "Reasoning",
        "é¦ĸåħĪ", "æĢĿèĢĥ",
        "à¸§à¸´à¹Ģà¸Ħà¸£à¸²à¸°à¸«à¹Įà¹Ĥà¸Īà¸Ĺà¸¢à¹Į",
        "à¸ģà¸£à¸°à¸ļà¸§à¸Ļà¸ģà¸²à¸£à¸Ħà¸´à¸Ķ",
        "à¸Ĥà¸±à¹īà¸Ļà¹ģà¸£à¸ģà¸¡à¸²à¸§à¸´à¹Ģà¸Ħà¸£à¸²à¸°à¸«à¹Į",
    }

    V = len(tokens)
    B = np.zeros((V, 3), dtype=np.float64)
    n_bad = n_han = n_for = n_vi = n_cam = n_glu = 0
    n_enl = n_ent = n_thb = n_zero = n_cot = 0

    for i in range(V):
        s = tokens[i]
        tt = tok_types[i]

        if tt == 3 or i >= 248044:
            if s == "<think>":
                B[i, 2] = -4.5
                n_cot += 1
            n_zero += 1
            continue

        if s in cot_guard:
            B[i, 2] = -4.5
            n_cot += 1

        L = len(s)
        if L == 0:
            n_zero += 1
            continue

        rb = [bmap.get(ch, 255) for ch in s]
        bad_byte = any(bk == 192 or bk == 193 or bk >= 245 for bk in rb)
        all_ascii = all(bk < 128 for bk in rb)

        if bad_byte:
            B[i, 0] = -6.0
            n_bad += 1
            continue

        if all_ascii:
            if (L >= 3 and rb[0] == 96 and rb[1] == 96 and rb[2] == 96) or (L >= 2 and rb[0] == 92):
                n_zero += 1
                continue
            if s in camel_allow:
                n_zero += 1
                continue

            lead_ws = is_ws_byte(rb[0])
            w0 = 0
            while w0 < L and is_ws_byte(rb[w0]):
                w0 += 1
            w1 = L - 1
            while w1 >= w0 and is_ws_byte(rb[w1]):
                w1 -= 1
            wlen = w1 - w0 + 1
            if wlen <= 0:
                n_zero += 1
                continue

            n_alpha = n_upper = n_lower = n_digit = n_punct = 0
            first_is_upper = False
            upper_after_first = False
            for k in range(w0, w1 + 1):
                bk = rb[k]
                if 65 <= bk <= 90:
                    if n_alpha == 0 and k == w0:
                        first_is_upper = True
                    else:
                        upper_after_first = True
                    n_alpha += 1
                    n_upper += 1
                elif 97 <= bk <= 122:
                    n_alpha += 1
                    n_lower += 1
                elif 48 <= bk <= 57:
                    n_digit += 1
                else:
                    n_punct += 1

            if n_alpha == 0:
                n_zero += 1
                continue

            if rb[w0] == 39 and n_lower >= 1:
                B[i, 0] = -4.5
                B[i, 1] = -1.8
                n_glu += 1
                continue

            if n_alpha == 1:
                if n_punct >= 1:
                    is_math_p1 = (rb[w0] == 40 or rb[w1] == 41 or rb[w0] == 94 or rb[w0] == 95) and rb[w0] != 42
                    if is_math_p1:
                        n_zero += 1
                    else:
                        B[i, 0] = -5.5
                        B[i, 1] = -2.0
                        n_glu += 1
                elif n_digit == 0:
                    ch1 = gpt2[rb[w0]]
                    if lead_ws and ch1 == "a":
                        B[i, 0] = -1.8
                        B[i, 1] = -3.2
                        n_enl += 1
                    elif lead_ws and ch1 == "A":
                        B[i, 1] = -1.0
                        n_ent += 1
                    elif (not lead_ws) and n_lower == 1 and ch1 in bare_1char_block:
                        B[i, 0] = -2.6
                        B[i, 1] = -3.6
                        n_enl += 1
                    else:
                        n_zero += 1
                else:
                    n_zero += 1
                continue

            s_low = ""
            if 2 <= n_alpha <= 12 and n_digit == 0:
                chars = []
                for k in range(w0, w1 + 1):
                    bk = rb[k]
                    if 65 <= bk <= 90:
                        chars.append(chr(bk + 32))
                    elif 97 <= bk <= 122:
                        chars.append(chr(bk))
                s_low = "".join(chars)

            if s_low and n_lower > 0 and s_low in sea_ascii:
                B[i, 0] = -6.5
                n_vi += 1
                continue

            is_simple_title = first_is_upper and (not upper_after_first) and n_upper == 1 and n_punct == 0 and n_digit == 0
            if n_upper >= 1 and n_lower >= 1 and not is_simple_title:
                B[i, 0] = -4.4
                B[i, 1] = -1.6
                n_cam += 1
                continue

            if n_punct >= 1:
                first_alpha_up = 65 <= rb[w0] <= 90
                if n_lower == 0 and first_alpha_up and rb[w0] != 47 and rb[w0] != 40:
                    n_zero += 1
                else:
                    B[i, 0] = -4.2
                    B[i, 1] = -1.5
                    n_glu += 1
                continue

            if n_lower == 0:
                if lead_ws or (s_low and (s_low in tech_allow or s_low in caps_bare_allow)):
                    n_zero += 1
                else:
                    B[i, 0] = -4.4
                    B[i, 1] = -1.6
                    n_glu += 1
                continue

            if n_upper == 0 and n_digit == 0:
                is_url_scheme = s_low in ("http", "https")
                if (lead_ws or is_url_scheme) and s_low and s_low in tech_allow:
                    n_zero += 1
                elif s_low and s_low in en_starters:
                    if lead_ws:
                        B[i, 0] = -2.2
                        B[i, 1] = -3.8
                    else:
                        B[i, 0] = -3.5
                        B[i, 1] = -4.5
                    n_enl += 1
                elif lead_ws:
                    B[i, 0] = -1.4
                    B[i, 1] = -2.8
                    n_enl += 1
                else:
                    B[i, 0] = -3.0
                    B[i, 1] = -4.2
                    n_enl += 1
                continue

            if is_simple_title:
                if s_low and s_low in en_starters:
                    B[i, 0] = -2.4
                    B[i, 1] = -4.0
                elif lead_ws:
                    B[i, 0] = -1.0
                    B[i, 1] = -2.4
                else:
                    B[i, 0] = -3.8
                    B[i, 1] = -1.5
                n_ent += 1
                continue

            n_zero += 1
            continue

        # Multi-byte UTF-8 RFC-3629 decode
        utf8_ok = True
        has_thai = has_han = has_hard_for = has_bi_for = False
        only_thai_or_ws = True
        thai_len = 0
        first_thai_cp = 0

        pos = 0
        while pos < L:
            b0 = rb[pos]
            if b0 < 128:
                cp = b0
                pos += 1
            elif 194 <= b0 <= 223:
                if pos + 1 < L and 128 <= rb[pos + 1] <= 191:
                    cp = (b0 - 192) * 64 + (rb[pos + 1] - 128)
                    pos += 2
                else:
                    utf8_ok = False
                    break
            elif 224 <= b0 <= 239:
                if pos + 2 < L and 128 <= rb[pos + 1] <= 191 and 128 <= rb[pos + 2] <= 191:
                    b1 = rb[pos + 1]
                    if (b0 == 224 and b1 < 160) or (b0 == 237 and b1 > 159):
                        utf8_ok = False
                        break
                    cp = (b0 - 224) * 4096 + (b1 - 128) * 64 + (rb[pos + 2] - 128)
                    pos += 3
                else:
                    utf8_ok = False
                    break
            elif 240 <= b0 <= 244:
                if (
                    pos + 3 < L
                    and 128 <= rb[pos + 1] <= 191
                    and 128 <= rb[pos + 2] <= 191
                    and 128 <= rb[pos + 3] <= 191
                ):
                    b1 = rb[pos + 1]
                    if (b0 == 240 and b1 < 144) or (b0 == 244 and b1 > 143):
                        utf8_ok = False
                        break
                    cp = (b0 - 240) * 262144 + (b1 - 128) * 4096 + (rb[pos + 2] - 128) * 64 + (rb[pos + 3] - 128)
                    pos += 4
                else:
                    utf8_ok = False
                    break
            else:
                utf8_ok = False
                break

            if 3584 <= cp <= 3711:
                has_thai = True
                if 3585 <= cp <= 3662:
                    if thai_len == 0:
                        first_thai_cp = cp
                    thai_len += 1
                else:
                    only_thai_or_ws = False
            elif is_han_cp(cp):
                has_han = True
                only_thai_or_ws = False
            elif cp >= 128 and is_hard_foreign_cp(cp):
                has_hard_for = True
                only_thai_or_ws = False
            elif cp >= 128 and is_bi_foreign_cp(cp):
                has_bi_for = True
                only_thai_or_ws = False
            elif not is_ws_byte(cp):
                only_thai_or_ws = False

        if not utf8_ok:
            all_cont = all(128 <= bk <= 191 for bk in rb)
            is_th_lead = (
                (L == 1 and rb[0] == 224)
                or (L == 2 and rb[0] == 224 and rb[1] in (184, 185))
                or (L == 2 and rb[0] == 32 and rb[1] == 224)
                or (L == 3 and rb[0] == 32 and rb[1] == 224 and rb[2] in (184, 185))
            )
            is_han_lead = (228 <= rb[0] <= 233) or (L >= 2 and rb[0] == 32 and 228 <= rb[1] <= 233)
            if all_cont or is_th_lead or rb[0] == 226 or rb[0] == 240:
                n_zero += 1
            elif is_han_lead:
                B[i, 0] = -1.2
                B[i, 1] = -6.8
                B[i, 2] = -2.5
                n_han += 1
            else:
                B[i, 0] = -6.5
                n_for += 1
            continue

        if has_han:
            B[i, 0] = -1.2
            B[i, 1] = -6.8
            B[i, 2] = -2.5
            n_han += 1
        elif has_hard_for:
            B[i, 0] = -7.5
            B[i, 1] = -6.0
            B[i, 2] = -2.5
            n_for += 1
        elif has_bi_for:
            B[i, 0] = -2.2
            B[i, 1] = -5.2
            B[i, 2] = -2.0
            n_for += 1
        elif has_thai:
            valid_lead = (3585 <= first_thai_cp <= 3630) or (3648 <= first_thai_cp <= 3652)
            nm = float(w_norms[i])
            if only_thai_or_ws and valid_lead and 2 <= thai_len <= 10 and 0.42 <= nm < 0.64:
                B[i, 1] = min(0.30, 0.27 * (0.65 - nm) / 0.20)
                n_thb += 1
            else:
                n_zero += 1
        else:
            n_zero += 1

    print(
        f"Built B [{V}, 3]: bad_utf8={n_bad}, han={n_han}, foreign={n_for}, sea_ascii={n_vi}, "
        f"camel={n_cam}, punct_glued={n_glu}, en_low={n_enl}, en_title={n_ent}, "
        f"th_boost={n_thb}, zero={n_zero}, cot={n_cot}",
        flush=True,
    )
    return B


def write_head_gguf(
    out_path: pathlib.Path,
    raw_kvs: list[bytes],
    alignment: int,
    tensor_name: str,
    cols: int,
    rows: int,
    ggml_type: int,
    data: bytes,
) -> None:
    def pack_str(s: str) -> bytes:
        b = s.encode("utf-8")
        return struct.pack("<Q", len(b)) + b

    hdr = bytearray()
    hdr += b"GGUF"
    hdr += struct.pack("<IQQ", 3, 1, len(raw_kvs))  # version=3, n_tensors=1, n_kv
    for blob in raw_kvs:
        hdr += blob
    hdr += pack_str(tensor_name)
    hdr += struct.pack("<IQQIQ", 2, cols, rows, ggml_type, 0)
    pad = (-len(hdr)) % alignment
    hdr += b"\x00" * pad

    out_path.parent.mkdir(parents=True, exist_ok=True)
    with open(out_path, "wb") as f:
        f.write(hdr)
        f.write(data)
    print(f"Wrote {out_path} ({(len(hdr) + len(data)) / (1024**2):.1f} MiB, {len(raw_kvs)} KVs)", flush=True)


def main() -> None:
    ap = argparse.ArgumentParser(description="Build standalone Q8_0 Wisp Thai output.weight GGUF for Strata")
    ap.add_argument("--activations", type=pathlib.Path, required=True, help="Path to qwen4_thai_activations.gguf")
    ap.add_argument("--src", type=pathlib.Path, required=True, help="Path to qwen4-iq4xs-trunk40.gguf (or full Qwen4 GGUF)")
    ap.add_argument("--out", type=pathlib.Path, required=True, help="Output path for wisp_thai_head_q8_0.gguf")
    ap.add_argument("--lam", type=float, default=16000.0, help="Ridge regularization lambda (default: 16000.0)")
    args = ap.parse_args()

    t0 = time.time()
    A = solve_ridge_detector(args.activations, args.lam)

    print(f"Loading Q8_0 output.weight + vocab + qwen4exp metadata from {args.src}...", flush=True)
    src = MinimalGGUF(args.src, keep_raw_kvs=True)
    W = read_q8_0_tensor(src, "output.weight")  # [248320, 2048] float32
    tokens = src.metadata["tokenizer.ggml.tokens"]
    tok_types = src.metadata["tokenizer.ggml.token_type"]
    assert W.shape[0] == len(tokens), f"{W.shape[0]} != {len(tokens)}"

    w_norms = np.sqrt(np.sum(W * W, axis=1))
    B = build_thai_mask(tokens, tok_types, w_norms)

    dW = (B @ A).astype(np.float32)
    w_norm = float(np.linalg.norm(W))
    dw_norm = float(np.linalg.norm(dW))
    print(f"Merged Rank-3 output.weight: ||W||={w_norm:.4f}, ||dW||={dw_norm:.4f}, rel={dw_norm / w_norm:.5f}", flush=True)

    q8_bytes = quantize_q8_0(W + dW)
    write_head_gguf(args.out, src.raw_non_tok_kvs, src.alignment, "output.weight", W.shape[1], W.shape[0], 8, q8_bytes)
    print(f"Done in {time.time() - t0:.2f}s!", flush=True)


if __name__ == "__main__":
    main()
