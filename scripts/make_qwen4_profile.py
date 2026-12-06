"""Generate an initial valid Strata expert profile (40 layers x 256 experts) for Qwen4-35B-A3B.

Strata's default bundled expert-profile.bin is shaped for Flash-Next (48 x 512) and is rejected
when loading Qwen4-35B-A3B (40 x 256). Pass the generated file to both --expert-profile and
--expert-profile-save so Strata refines hot-expert rankings during real sessions.

Usage:
    python scripts/make_qwen4_profile.py --out D:\\AI\\qwen4unc\\strata_iq4xs\\profile_qwen4.bin
"""
import argparse
import pathlib
import struct


def build_profile(out_path: pathlib.Path, n_layers: int = 40, n_experts: int = 256) -> None:
    total = n_layers * n_experts
    buf = bytearray()
    buf += struct.pack("<4s5I", b"STRP", 1, n_layers, n_experts, total, total)
    for layer in range(n_layers):
        for expert in range(n_experts):
            buf += struct.pack("<HH", layer, expert)
    buf += struct.pack(f"<{total}I", *([1] * total))

    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_bytes(buf)
    print(f"Wrote {out_path} ({len(buf):,} bytes, {n_layers}x{n_experts} experts)")


def main() -> None:
    ap = argparse.ArgumentParser(description="Generate Qwen4-35B-A3B initial Strata expert profile")
    ap.add_argument("--out", type=pathlib.Path, default=pathlib.Path("profile_qwen4.bin"))
    ap.add_argument("--layers", type=int, default=40)
    ap.add_argument("--experts", type=int, default=256)
    args = ap.parse_args()
    build_profile(args.out, args.layers, args.experts)


if __name__ == "__main__":
    main()
