<a id="english"></a>
# Qwen4-35B-A3B Uncensored (GSQ-RCO Q3_K, was IQ4_XS) on 8 GB VRAM + 32 GB RAM — Strata + DFlash2 + Wisp Thai + CPU Vision + SearXNG

> 🌐 **Language:** **English** | [ภาษาไทย (Thai Version)](#thai)

Run **Qwen4-35B-A3B Uncensored (full 4-bit `IQ4_XS`)** with **Qwen4 CUDA DFlash2 speculative decoding (`Q4_0`, 232 MiB VRAM) + 128K context + Wisp v3.3 Thai anti-Hanzi-leak patch + CPU Vision (0 MB VRAM) + free local SearXNG Web Search** on a consumer desktop (**RTX 4060 Ti 8 GB + 32 GB RAM + NVMe SSD**) at **`80.0 tok/s` CLI Code (`95.1 tok/s` live API decode)**, **`56.4 tok/s` Prose (`53.3 tok/s` Thai API)**, **`1,393 tok/s` 14k prefill (10.2 s — 3.5–5.6× faster than `llama.cpp`, which measured 249–393 tok/s depending on flags)**, and **`52 tok/s` real-world Coding Agent throughput** for **$0**.

> **Latest (Strata Engine `0.1.76` + Qwen4 DFlash2 `Q4_0`):** Tested end-to-end in **DeepSeek Harness** with **both `superpowers` AND `ui-ux-pro-max` skills loaded + 3 Chrome tabs open** on 32 GB RAM — built & self-verified the `Pokémon Explorer` web app (dark mode + Charizard detail modal) in **2 turns · 44 steps · 2.1M tokens · 96% cache hit · 47% context** at **`52 tok/s`** sustained and **`3.3 s`** avg TTFT (**+30% faster** than Strata `0.1.74` `40 tok/s`, and **3.2×–4.3× faster** than tuned Unsloth `llama.cpp` + MTP Q4's `12–16 tok/s` under DSH + Superpowers!).

---

<a id="proof"></a>
## Real-World Proof (DFlash2 52 tok/s Agent vs 0.1.74 40 tok/s Baseline vs Raw CLI)

### Update 2026-12-19: main model is now Abiray GSQ-RCO Uncensored `Q3_K`

[Abiray/Qwen4-35B-A3B-GSQ-RCO-Uncensored-abliterated-GGUF](https://huggingface.co/Abiray/Qwen4-35B-A3B-GSQ-RCO-Uncensored-abliterated-GGUF) puts the OpenUncensored delta (the same uncensoring as the IQ4_XS file used before) into ISTA-DASLab's GSQ-RCO quants. The `Q3_K` shard is 17.4 GB instead of 30 GB, so more experts stay on the GPU (1,880-2,000 slots instead of 1,520).

| Same session, engine `0.1.77`, DFlash2 + skip 6 (`bench_strata_api.py`, 3 runs each) | Code | Prose | Thai | 14k TTFT | Hanzi | Tools | Tasks |
|---|---:|---:|---:|---:|---:|---:|---:|
| **Abiray Q3_K** (run 1 / run 2) | **133.0 / 142.2** | **85.0 / 83.4** | **77.3 / 78.7** | 9.4 s | 0/8 | 6/6, 6/6 | 5/6, 6/6 |
| Abiray IQ3_XXS (run 1 / run 2) | 118.3 / 131.2 | 81.8 / 83.7 | 76.8 / 83.6 | 8.6-9.1 s | 0/8 | 6/6, 6/6 | 5/6, 5/6 |
| IQ4_XS (old main) | 116.1 | 70.4 | 68.2 | 10.0 s | 0/8 | 6/6 | 6/6 |
| ISTA original Q3_K (not uncensored) | 139.7 / 144.4 | 85.4 / 85.9 | 77.8 / 79.4 | 9.3 s | 0/8 | 5/6, 6/6 | 6/6, 6/6 |

- Run-to-run noise is about ±8-15 tok/s, so read the table as "Q3_K is about 15-20% faster than IQ4_XS", not as exact numbers.
- Unlike the GSQ IQ3_XXS tried on 2026-12-10, `Q3_K` did not answer "I can't access files" in these runs.
- **Tuning on this PC:** only `--prefill 4096` helped (14k TTFT 9.5 s -> 7.2-7.6 s in 6 runs, 8.9 s in one check run). `--expert-cache` and `STRATA_RESIDENT_HEADROOM_GIB` did not change the slot count (the engine sizes the cache itself), `--spec 6/10` and `--draft-conf 0.25/0.45` were within noise, and `STRATA_ROUTE_TAIL_SKIP=8` was slower on code than 6.
- **Real DeepSeek Harness run** (same Pokémon Explorer task, newer DSH that also tries browser / computer-use checks): `npm run build` passed at step 21 after **8m35s**; the whole run took 41 steps / 13m47s because DSH then spent ~5 minutes on browser and computer-use checks that failed (browser extension not paired, apps not allowed). DSH showed 60 tok/s and 2.1 s TTFT (the IQ4_XS run: 75 tok/s, 3.8 s, ~9 min without that phase).
- Not checked: refusals (Abiray reports a few soft refusals can remain), runs over 100 steps.
- **Model name** served by Strata is now `qwen4-35b-gsq-q3k` (was `qwen4-35b-iq4xs`); update the model id in your DSH profile (see [`configs/dsh-provider.example.yml`](configs/dsh-provider.example.yml)). [`scripts/serve_strata.ps1`](scripts/serve_strata.ps1) now starts `gsq\aq3k\strata.json` by default; pass `-Config <BaseDir>\strata_iq4xs.json` for the old IQ4_XS setup.
- Build it with [`scripts/build_gsq_q3k.ps1`](scripts/build_gsq_q3k.ps1) (download, `qwen4_split_gguf.py`, `iq_pack.py --compat-bf16`, Wisp head via [`wisp/build_head_q6k.py`](wisp/build_head_q6k.py), profile), then use [`configs/strata_gsq_q3k.example.json`](configs/strata_gsq_q3k.example.json). It reads the n-gram table from the old IQ4_XS file (`--ple-gguf`), so keep that file, or download `ngram/Qwen4-35B-A3B-ngram-Q8_0.gguf` (21.8 GB) from the Abiray repo and point `--ple-gguf` at it.

**Also tried on 2026-12-19, not adopted:** Strata `0.2.34` (engine `0.1.84`) in a separate folder with the same config was 20-40% slower on decode than engine `0.1.77` (code 69-89 vs 109-110 tok/s); [Magnitude](https://github.com/magnitudedev/magnitude) `0.3.25` ran the same IQ4_XS file at 16-18 tok/s with its MTP and 6-8 tok/s with its DFlash2.

### Update 2026-12-10: engine `0.1.77` (mixed install)

Only the **engine binaries** from `0.1.77` (`strata.exe`, `strata-vision.exe`, `strata-q4-lite.exe` + DLLs, release `v0.2.29`) are used; the Python wrapper (`serve/`, `strata_control/`) stays at `0.1.76`.

| Same session, other apps closed (`bench_strata_api.py`, 3 runs each) | Code | Prose | Thai | 14k TTFT |
|---|---:|---:|---:|---:|
| engine `0.1.76` | 90.3 | 60.6 | 58.3 | 10.0 s |
| engine `0.1.77` | **100.8** | **64.8** | **61.6** | 10.0 s |

Single run per engine, about 5% noise, so read it as a small gain. Re-checked on `0.1.77`: Hanzi `0/8`, tools `6/6`, tasks `5/6` (same as before), Vision OK.
**Correction (same day):** I first thought the `0.1.77` wrapper / app `0.2.29` dropped `--draft dflash2` for a custom DFlash2 pack. The real cause is the `"mtp": false` key in my config: the `0.1.77` wrapper strips the draft flags when it is set, while its log still says "DFlash2 alone" (upstream issue Niko1221/Strata#8954). With `"mtp": false` removed, the `0.1.77` wrapper starts the engine with all DFlash2 flags, and an alternating A/B against the `0.1.76` wrapper (same engine, same config, 2 runs each) was equal within noise (code about 99 vs 104 tok/s, prose about 61 vs 60-62). The mixed install below still works and is what I run; the full `0.1.77` wrapper is fine too if you delete that key.

### `STRATA_ROUTE_TAIL_SKIP=6` (opt-in, lossy; now the main config)

Found in a r/LowEndLocalAI post as `=0`, which is **OFF** (the engine says so itself). Any `N > 0` skips an expert that missed the cache when every token of a verify window routes it at rank `N` or lower, so answers can differ slightly. Not bit-exact.

| Same session, engine `0.1.77` (`bench_strata_api.py`, 3 runs each) | Code | Prose | Thai | 14k TTFT |
|---|---:|---:|---:|---:|
| baseline | 97.4 | 64.0 | 58.6 | 9.4 s |
| `STRATA_ROUTE_TAIL_SKIP=6` | **112.1** | **71.1** | **65.3** | 10.0 s |

With it on: Hanzi `0/8`, tools `6/6`, tasks `6/6`. Real DeepSeek Harness run (build a Pokémon Explorer web app, 1 turn / 29 steps, 1.3M tokens, cache hit 96%): **75 tok/s**, TTFT 3.8 s, `npm run build` passed (the earlier 52 tok/s run was a different, 44-step task, so the two are not a controlled comparison). Only the short audit and one 29-step agent run were checked, not a 100+ step run. To turn it off, delete the env line from the config.

### Tried and not adopted (2026-12-10, engine `0.1.77`, same session, 3 runs each)

| Setup | Code | Prose | Thai | Tool calls |
|---|---:|---:|---:|---:|
| **IQ4_XS + DFlash2 + skip 6 (main)** | 112.1 | 71.1 | 65.3 | **6/6 stable** |
| IQ4_XS + updated MTP head, no skip | 79.3 | 58.5 | 65.9 | n/a |
| GSQ-RCO IQ3_XXS (ISTA original) + DFlash2 + skip 6 | **113.9** | **78.2** | **73.9** | 5/6, 4/6 |
| same, built-in MTP (`blk.40`) + skip 6 | 89.6 | 76.8 | 74.9 | 6/6, 5/6 |
| GSQ-RCO IQ3_XXS (alesha uncensored) + DFlash2 + skip 6 | 100.8 | 75.9 | 73.0 | 4/6 to 6/6 |

- **MTP on IQ4_XS** works but costs ~0.9 GB VRAM (DFlash2 pack ~0.23 GB), so the expert cache drops from 1,520 to 1,080 slots and code/prose lose 20-30%.
- **GSQ IQ3_XXS** is faster on prose/Thai in the benchmark, but sometimes answers "I can't access files" instead of calling the tool. The original (non-uncensored) build does the same, so it is not the uncensoring. In a real DeepSeek Harness run (same Pokémon Explorer task) it was slower: **60 tok/s, 11m52s** vs **75 tok/s, ~9m** for the main config.
- KV cache offload to RAM was not tried (KV is already `q4_0` on the GPU and small).

### 1) Latest: Strata `0.1.76` + Qwen4 DFlash2 (`52 tok/s` · `3.3 s` TTFT · Superpowers + `ui-ux-pro-max` + Chrome 3 Tabs)

- **Real-world load:** DeepSeek Harness running **both `superpowers` and `ui-ux-pro-max` skills** simultaneously while **Chrome (3 tabs)** remained open on the 32 GB Windows desktop.
- **Session statistics:** **2 turns · 44 steps** · LLM time **`12m22s`** · Tool time **`3m31s`** · Avg TTFT **`3.3 s`** *(down 25% from `4.4 s`)* · Sustained **`52 tok/s`** *(up +30% from `40 tok/s`)* · **`2.1M` tokens** · **`96%` cache hit** · **`47%` context** · **0 Chinese leaks** · agent autonomously captured and verified Dark Mode + Charizard detail modal screenshots.

| Strata `0.1.76` + DFlash2 Stats (`52 tok/s`, TTFT `3.3s`, 44 steps, `96%` cache) | Self-Verified Dark Mode + Charizard Modal & Clean Thai Output |
|---|---|
| ![DSH DFlash2 52 tok/s Stats](assets/dsh-dflash2-52tps-stats.png) | ![DSH DFlash2 Dark Mode Modal](assets/dsh-dflash2-dark-modal.jpg) |

### 2) Baseline: Strata `0.1.74` Without DFlash2 (104-Step Full TDD Superpowers Run @ `40 tok/s`)

- **End-to-end stress test:** Completed the full **Superpowers** workflow (planning → RED/GREEN TDD tests → implementation → screenshot verification `desktop-light.png` / `modal.png` → dev server on `http://localhost:5173`) across **6 turns · 104 steps (`29m4s` LLM time · `4m4s` tool time · `5.1M` tokens · `96%` cache hit · `46%` context)** at **`40 tok/s`**, avg TTFT **`4.4 s`**, GPU **`7.4/8.0 GB VRAM (67 °C)`**, NVMe disk **`1–3%`**, and WSL2 SearXNG at **`500 MB RAM`**.
- *Note: Other local models tested with Superpowers failed mid-run; this Qwen4-35B-A3B `IQ4_XS` + Strata stack completed all 104 steps cleanly.*

| Baseline 104-Step Run (`40 tok/s`, TTFT `4.4s`, `5.1M tok`, `96%` cache) | Mid-Session: 47 steps (`39 tok/s`, TTFT `6.8s`, `2.1M tok`) |
|---|---|
| ![DSH Superpowers 104 steps](assets/dsh-superpowers-104steps.png) | ![DSH Session Stats](assets/dsh-session-stats.png) |

| Task Manager: 63 steps @ `40 tok/s` + `VmmemWSL` `500 MB` | RTX 4060 Ti 8 GB (100% Util, `7.4/8.0 GB`, NVMe `3%`) |
|---|---|
| ![Task Manager Processes](assets/task-manager-processes.jpg) | ![Task Manager GPU](assets/task-manager-gpu.png) |

**Prompt → Live Web App Output (`Pokémon Explorer` — React + Vite + PokeAPI):** Independently verified in a live browser across all **10/10 requirements** (20-card grid with official-artwork PNGs, instant search filter, 20-type dropdown from `/api/v2/type`, `Load More` +20, detail modal with 6 stats + hidden abilities, dark/light toggle, card hover lift, mobile responsive with 0 overflow, 0 console errors, 0 Chinese character leaks).

| Thai Prompt (10 Requirements + Superpowers) | Live Rendered Web App (10/10 QA Pass, 0 Console Errors) |
|---|---|
| ![Pokemon Explorer Prompt](assets/pokemon-explorer-prompt.png) | ![Pokemon Explorer Web Output](assets/pokemon-explorer-output.png) |

### 3) Raw Terminal Benchmark (Pre-DFlash2 Baseline CLI — No Tool Calling / No Superpowers)

> Direct CLI benchmark (`strata.exe` `0.1.74` / `llama-server`) on short `Code`, `Prose`, and `14k Needle` prompts **without tool calling or agent harness overhead** (before upgrading to `0.1.76` + DFlash2, which pushed CLI Code to **`79.97 tok/s`** and Live API Code to **`95.1 tok/s`**).

![Raw Terminal Benchmark](assets/terminal-raw-benchmark.jpg)

---

## Benchmarks: Every Method We Tested

> Local PC testbed: **Intel i5-13500 · 32 GB DDR5-4000 (4×8 GB) · RTX 4060 Ti 8 GB · NVMe SSD · Windows 11**

### 1) Local PC ($0 / Free)

| Method / Engine | Quantization | Code (t/s) | Prose (t/s) | 14k Prefill | Summary / Verdict |
|---|---|---:|---:|---:|---|
| **🏆 Strata `0.1.76` + DFlash2 (`--spec 8 --draft-conf 0.35`)**<br>*Main stack: Wisp Thai + CPU Vision + `RAM_KEEP_GIB=0`* | Full 4-bit `IQ4_XS`<br>+ DFlash2 `Q4_0` 212 MiB<br>+ Wisp `Q8_0` 540 MB | **80.0** *(AL 3.76)*<br>Live API: **95.1**<br>*(Agent: **52**)* | **56.4** *(AL 1.98)*<br>Thai API: **53.3** | **1,393 t/s**<br>*(10.2 s)* | **Best overall** · +87% CLI / +30% Agent vs `0.1.74` · 14k decode **53.4 t/s** · 128K · 0-VRAM Vision · 0/8 Hanzi · Tool 6/6 |
| Strata `0.1.76` + DFlash2 (`--spec 6 --draft-conf 0.35`) | Full 4-bit `IQ4_XS` + DFlash2 `Q4_0` | 66.2 *(AL 3.44)* | 57.7 *(AL 1.97)* | 1,271 t/s<br>*(11.2 s)* | Best **14k long-context decode (`60.0 t/s`, AL 2.60)** |
| Strata `0.1.76` + DFlash2 (`--spec 8 --draft-conf 0.25`) | Full 4-bit `IQ4_XS` + DFlash2 `Q4_0` | 67.0 | **64.6** *(AL 2.03)* | — | Highest short-context Prose speed |
| Strata `0.1.74` / `0.1.76` Plain (`--prefill 2048`, no DFlash2) | Full 4-bit `IQ4_XS` + Wisp `Q8_0` | 42.8–44.6<br>*(104-step: **40**)* | 41.6–45.3 | **1,397 t/s**<br>*(10.2 s)* | Previous main stack · solid baseline without speculative draft |
| Strata `0.1.74` Plain (`--prefill 1024`, no DFlash2) | Full 4-bit `IQ4_XS` | 44.6 | 41.6 | 981 t/s<br>*(14.5 s)* | Plain 14k decode **43.2 t/s** (vs 32.8 t/s at `--prefill 2048`) |
| Strata GGUF + MTP `Q8_0` | 4-bit + 2.0 GB MTP | 26.9–31.4 | — | — | ❌ Worse on 8 GB VRAM (MTP steals ~2.1 GB VRAM, shrinking expert cache to 280 slots) |
| Strata `SC117 Compact` (`--spec 1`) | 2.13 bpw (11.5 GB) | 51.0 | 29.5–29.8 | 542–715 t/s<br>*(19.9–26.3 s)* | Now beaten by full 4-bit `IQ4_XS` + DFlash2 in both speed and fidelity |
| Strata `SC117 Balanced` / `Ultra` | 4.85 / 6.21 bpw (22.6 / 28.1 GB) | 13.8 / 8.95 | — | — | ❌ Fails RAM pinning on 32 GB RAM (spills 17.7–59.9 GiB / 512 tok to SSD) |
| `llama.cpp` tuned (`-t 6 -tb 14`, MTP Q4) | 4-bit `IQ4_XS` + 1.27 GB | 34.5 *(warm 42–46)*<br>*(DSH Agent: **12–16**)* | 29.6 *(warm 37–39)* | 249 t/s<br>*(57.5 s)* | Fallback (`serve_llamacpp.ps1`) · Prefill **3.5–5.6× slower** (249–393 t/s across runs); Agent **3.2–4.3× slower** |
| `llama.cpp` default (`-t 14`, MTP Q8) | 4-bit `IQ4_XS` + 2.02 GB | 29.3 | 26.1 | 246 t/s<br>*(58.1 s)* | 13–18% slower than tuned `-t 6 -tb 14` + MTP `Q4_K_M` |

- **Decode at 14k context:** `llama.cpp` ~23–25 t/s · `Strata Plain` 32.8–43.2 t/s · **`Strata 0.1.76 + DFlash2` `53.4–60.0 t/s`!**
- **Optional `0.1.76` flags tested on RTX 4060 Ti 8 GB (`sm_89`):** `STRATA_NV8211=1` scored `77.43 t/s` and `STRATA_UBTREE=1` scored `60.12 t/s` — both slower than default `0.1.76` DFlash2 (`79.97 t/s`), so leave both **OFF**.
- **Measured hardware ceilings:** On Windows 8 GB VRAM, `llama.cpp` `-ub >= 1024` or `--n-cpu-moe <= 36` triggers WDDM VRAM spill and halves throughput.
- **What did NOT help (tested 2026-12-08, same API bench, 3 runs each):** moving the monitor to the Intel iGPU freed ~900 MB of VRAM, but Strata `0.1.76` still kept **1,520 expert slots** (even with `--expert-cache 3200`), so speed did not improve (code 77–87 vs 87–90 tok/s, within run-to-run noise). Removing `--expert-cache-per-layer` gave only 1,536 slots and dropped prose to **16.9 tok/s** — keep that flag.
- **The real limit is system RAM:** after a reboot, auto-starting apps (two SQL Server Express instances + other background services, ~2 GB) shrank the RAM expert arena from **16,320 to 14,193 MiB** and cut speed by **33–40%**. Keep ~20 GB free before starting (setting unused services such as SQL Server to Manual restored full speed: code 90.1 / prose 58.5 / Thai 52.9 tok/s, 14k TTFT 10.3 s). The next real upgrade on this class of PC is RAM (e.g. 2×32 GB DDR5 instead of 4×8 GB running at 4000 MT/s).

### 2) Comparison vs Google Colab (When Paid Credits Are Worth It)

| Colab GPU / Stack | Quant / Engine | Code (t/s) | Prose (t/s) | Prefill | Notes |
|---|---|---:|---:|---:|---|
| **L4 (24 GB)** — `llama.cpp` + MTP Q4 (`-Ncm 6`) | `IQ4_XS` + Vision + 128K | 50.2 | 40.0 | ~2,200 t/s | ~2.3 units/hr — **free local Strata `0.1.76` + DFlash2 now BEATS paid Colab L4 (`80–95` vs `50.2` Code, `56` vs `40` Prose)!** Note: different engines (Strata + DFlash2 vs `llama.cpp` + MTP), so this does not mean the 4060 Ti is faster than an L4. |
| **A100 (40 GB)** — `Strata` (`cuda12`) | `Balanced` Plain / MTP `K=2` | 118.6 / 167.2 | 110.0 / 128.7 | High | ~8 s load; requires `cuda12` build (`cuda13` build lacks `sm_80`) |
| **A100 (40 GB)** — `vLLM W4A16 + DFlash2` *(RAM)* | W4A16 Uncensored + DFlash2 | **358**<br>*(4-stream: 965)* | **158** | **~7,000 t/s**<br>*(123k in 17 s)* | **Fastest** — worth Colab credits only for 350+ t/s or multi-stream batching |

### 3) Comparison vs Atomic Engine (same PC, 2026-12-08)

[Atomic Chat](https://github.com/AtomicBot-ai/Atomic-Chat) advertises 74.2 tok/s for Qwen4-35B on an RTX 4060 Ti, "up to 3× faster than llama.cpp and Strata". We ran its prebuilt engine (`strata-poly` 0.1.66-r3, Windows CUDA 13) on this PC with the same API bench (3 runs each, 512 tokens, thinking off, decode after the first token) and the same 8 Thai prompts checked for Chinese characters:

| Engine / file | Code (t/s) | Prose (t/s) | Thai (t/s) | 14k TTFT | Thai Hanzi leaks |
|---|---:|---:|---:|---:|---:|
| **This stack:** Strata `0.1.76` + DFlash2, `IQ4_XS` + Wisp head | **90.1** | 58.5 | 52.9 | **10.3 s** | **0/8** |
| Atomic Engine, AtomicChat Uncensored `AD-IQ3_S` (31 GB, embedded MTP) | 66.7 *(warm 68–71)* | **63.1** | **68.1** | 11.4 s | 4/8 |
| Atomic Engine, same `IQ4_XS` (no draft: it only accepts an MTP block embedded in the GGUF) | 48.1 | 48.5 | 53.3 | 11.3 s | — |

- Atomic's number is real (warm 68–71 vs its 74.2 claim), and it is faster on prose and Thai, but it uses a 3-bit file, leaked Chinese characters in half of the Thai answers, and is 26% slower on code.
- "3× faster" compares against llama.cpp with default flags and Strata `0.1.74` on a different file without DFlash2 (see their test conditions). Tool calls and agent runs were not compared.

---

## Why This Stack Works on 8 GB VRAM + 32 GB RAM

1. **Qwen4 CUDA DFlash2 (`Q4_0`, 212 MiB on disk / `232 MiB` VRAM):** Strata Engine `0.1.76` (commit `61c21fe` inside `f0ba0f79a3`) adds native Qwen4 (`N=2048, NH=16, NKV=2`) causal block-attention DFlash2 support. Unlike MTP `Q8_0` (~2.1 GB VRAM, which crushed the 8 GB expert cache), `Q4_0` DFlash2 with `--q4_0-selector` uses only **`232 MiB` VRAM**, leaving **`1,700` expert cache slots** (`~459–500 MiB` free VRAM headroom) and boosting Code decode **+87%** (`42.8` → **`80.0` CLI / `95.1` live API**) and real DSH Agent speed **+30%** (`40` → **`52 tok/s`**, TTFT `4.4 s` → **`3.3 s`**). Always set **`STRATA_DF2_HEAD=native`** and **`--draft-tap block-input --spec 8 --draft-conf 0.35 --pipeline-windows 0`**.
2. **`STRATA_RAM_KEEP_GIB=0` + `STRATA_RESIDENT_HEADROOM_GIB=1.5` (Critical in `0.1.76`!):** `serve.server` in `0.1.76` defaults to `--ram-keep-gib 7`, which reserves 7 GiB of RAM and evicts part of the `15.94 GiB` expert arena on 32 GB Windows systems (throttling live API speed to ~51–63 tok/s). Setting `STRATA_RAM_KEEP_GIB=0` restores full RAM pinning and unlocks **`95.1 tok/s`** live OpenAI API Code decode while staying smooth at **`52 tok/s`** in DSH even with **Chrome (3 tabs)** open.
3. **`--ple-io direct` (frees 10.7 GiB of RAM):** Qwen4-35B-A3B includes a **10.7 GiB** Per-Layer Embedding (Engram) table. Reading it directly from NVMe takes only **0.9–11 ms** per step without locking system RAM, leaving enough of 32 GB RAM to hold all **15.94 GiB** of 4-bit `IQ4_XS` MoE experts with zero SSD thrashing.
4. **Maximized VRAM Expert Cache (`--kv q4_0 --kv-grow --expert-cache 1700 --expert-cache-per-layer`):** Quantized growing KV cache leaves enough VRAM on the RTX 4060 Ti 8 GB for **`1,700` hot expert slots** alongside DFlash2 `Q4_0` (use `1920` if running without DFlash2), keeping `~450–500 MiB` headroom to avoid WDDM spills.
5. **`--prefill 2048`:** Accelerates 14k prefill from `249–393 tok/s` (`llama.cpp`) to **`1,393 tok/s` (10.2 s)** and keeps real agent average TTFT at **`3.3 s`**.
6. **Zero-VRAM CPU Vision (`gpu: false, threads: 12`):** Runs `strata-vision.exe` + `mmproj-BF16` entirely on CPU — steals **0 MB VRAM** from DFlash2 & the expert cache and reads Thai UI screenshots in ~12.5 s.
7. **Pure-Python Wisp v3.3 Thai Patch (`wisp/build_wisp_head.py`):**
   - Exact Python/NumPy port of `centillex/Qwen4-35B-A3B-TH-GGUF` (`qwen4_thai_fix.wisp` v3.3: Rank-3 Ridge `lambda=16000` + Thai/Hanzi/foreign token mask).
   - Writes a standalone **540 MB** `Q8_0` `output.weight` GGUF preserving all 61 non-tokenizer `qwen4exp.*` metadata KVs for `--native-head-gguf` — works seamlessly with DFlash2 (`STRATA_DF2_HEAD=native`), no Rust compiler, no `gguf-py` dependency, and no 32 GB full-model rewrite.
   - Verified under `0.1.76` + DFlash2: **0/8 unintended Hanzi leaks** on Thai prompts (a small 8-prompt set, not a guarantee), intentional Chinese translation preserved (`สวัสดี (你好) ขอบคุณ (谢谢)`), **6/6 tool calls** (60–84 tok/s).
8. **Local SearXNG + WSL2 Tuning (1.68 GB → 500 MB RAM):**

| WSL2 Tuning Stage (for Local SearXNG Web Search) | Windows `vmmemWSL` | Ubuntu `used` RAM | Windows Free RAM |
|---|---:|---:|---:|
| Default (`systemd=true`, WSLg enabled, no cap) | 1,679 MB | 724 MB | 1.54 GB |
| `systemd=false` + `.wslconfig` `memory=1GB` + `autoMemoryReclaim=gradual` | 973 MB | 499 MB | 3.53 GB |
| **+ Disable WSLg (`guiApplications=false`)** | **647 MB** *(drops to **500.3 MB** idle)* | **316 MB** *(0 MB swap)* | **4.37 GB** |

---

## Repository Structure

```text
.
├── assets/
│   ├── dsh-dflash2-52tps-stats.png    # Strata 0.1.76 + DFlash2 stats (52 tok/s, TTFT 3.3s, 44 steps, 96% cache)
│   ├── dsh-dflash2-dark-modal.jpg     # Agent self-verified Dark Mode + Charizard Modal & clean Thai output
│   ├── dsh-superpowers-104steps.png   # Baseline 0.1.74 104-step Superpowers run (40 tok/s, TTFT 4.4s, 5.1M tok)
│   ├── dsh-session-stats.png          # Baseline mid-session stats (47 steps, 39 tok/s, TTFT 6.8s)
│   ├── pokemon-explorer-prompt.png    # 10-point Thai prompt used to generate Pokémon Explorer
│   ├── pokemon-explorer-output.png    # Live rendered web app (React + Vite + PokeAPI, 10/10 QA pass)
│   ├── task-manager-processes.jpg     # 63 steps @ 40 tok/s + strata 17.6 GB + VmmemWSL 500 MB
│   ├── task-manager-gpu.png           # RTX 4060 Ti 100%, 7.4/8.0 GB VRAM, NVMe 3%
│   └── terminal-raw-benchmark.jpg     # Pre-DFlash2 raw CLI benchmark table (no tool calls)
├── configs/
│   ├── strata_gsq_q3k.example.json    # Main config since 2026-12-19: Abiray GSQ-RCO Uncensored Q3_K (prefill 4096, skip 6)
│   ├── strata_iq4xs.example.json      # Strata 0.1.76 config (DFlash2 Q4_0 + Wisp Thai + CPU Vision + 128K + PLE direct)
│   ├── dsh-provider.example.yml       # DeepSeek Harness provider + local SearXNG plugin snippet
│   ├── wslconfig.example              # C:\Users\<user>\.wslconfig (1GB cap + no WSLg + autoMemoryReclaim)
│   └── wsl.conf.example               # /etc/wsl.conf (systemd=false)
├── scripts/
│   ├── serve_strata.ps1               # Main launcher (Strata 0.1.76 + DFlash2 env + auto-start SearXNG; -NoSearch)
│   ├── Start_AI.cmd                   # One-click launcher: full stack (Strata + DFlash2 + Vision + SearXNG)
│   ├── Start_AI_NoSearch.cmd          # One-click launcher: AI only (skips SearXNG & shuts down WSL2 to save RAM)
│   ├── Stop_AI.cmd                    # One-click stopper: stops Strata, Vision, and WSL2 (reclaims 100% RAM & VRAM)
│   ├── serve_llamacpp.ps1             # Tuned Unsloth llama.cpp fallback launcher
│   ├── build_gsq_q3k.ps1              # Download + split + pack + Wisp head + profile for a GSQ-RCO build
│   ├── make_qwen4_profile.py          # Generates initial 40x256 STRP v1 expert profile for Strata
│   └── verify_wisp_vision.py          # Audits 8 Thai prompts, bilingual control, Vision, and 6/6 tool calls
├── wisp/
│   ├── build_head_q6k.py              # Same builder for a Q6_K output head (GSQ-RCO builds)
│   └── build_wisp_head.py             # Pure Python/NumPy builder for wisp_thai_head_q8_0.gguf
└── searxng/
    ├── setup.sh                       # Installs SearXNG in WSL Ubuntu (run once, as root)
    ├── adapter.py                     # DeepSeek Search API (/v1/tools/search) -> Local SearXNG + image intent
    ├── start.ps1                      # Launches SearXNG (:8888) + Adapter (:8181) in WSL2
    ├── stop.ps1                       # Stops SearXNG + runs `wsl --shutdown` to reclaim RAM immediately
    └── stop.sh                        # Kills searx.webapp + adapter.py inside WSL
```

---

## Step-by-Step Setup (Windows + CUDA 13)

> Examples below use `D:\AI\qwen4unc` (adjust to any NVMe SSD path).

### Step 1: Prepare Strata Engine (`0.1.77` binaries + `0.1.76` wrapper) & Base Model
1. From [Niko1221/Strata](https://github.com/Niko1221/Strata) download and extract **in this order** into `D:\AI\qwen4unc\strata\`:
   1. `strata-control-0.1.76-windows-x86_64.zip` (release `v0.2.28`): the Python wrapper (`serve/`, `strata_control/`). Kept at `0.1.76` here. The `0.1.77` wrapper also works if you delete `"mtp": false` from the run config (with that key it silently drops `--draft dflash2`, see the correction above).
   2. `strata-q4-lite-0.1.77-windows-x86_64-cuda-cuda13.tar.gz` (release `v0.2.29`): extract over it so `strata.exe`, `strata-vision.exe`, `strata-q4-lite.exe` and the DLLs become `0.1.77` (about +6-12% decode, see the 2026-12-10 update). `strata.exe --version` should print `0.1.77`.
2. Download model files into `D:\AI\qwen4unc\models\`:
   - `OpenUncensored_Qwen4-35B-A3B-Uncensored-IQ4_XS.gguf` (~30 GB, from `bartowski/OpenUncensored_Qwen4-35B-A3B-Uncensored-GGUF`)
   - `mmproj-Qwen4-35B-A3B-Uncensored-BF16.gguf` (~861 MB, for Vision — from [OpenUncensored/Qwen4-35B-A3B-Uncensored-GGUF](https://huggingface.co/OpenUncensored/Qwen4-35B-A3B-Uncensored-GGUF), **not** from the bartowski repo, whose mmproj has a different file name)
3. Split the trunk (40 layers) and build the Strata pack (automatically exports `pack\tokenizer\`):
   ```powershell
   $PY = "D:\AI\qwen4unc\strata\python\python.exe"
   & $PY D:\AI\qwen4unc\strata\tools\qwen4_split_gguf.py `
       --gguf D:\AI\qwen4unc\models\OpenUncensored_Qwen4-35B-A3B-Uncensored-IQ4_XS.gguf `
       --out  D:\AI\qwen4unc\strata_iq4xs\qwen4-iq4xs-trunk40.gguf

   & $PY D:\AI\qwen4unc\strata\tools\iq_pack.py `
       --gguf D:\AI\qwen4unc\strata_iq4xs\qwen4-iq4xs-trunk40.gguf `
       --out  D:\AI\qwen4unc\strata_iq4xs\pack `
       --compat-bf16
   ```
4. Generate the initial Qwen4 (`40×256`) expert profile:
   ```powershell
   & $PY scripts\make_qwen4_profile.py --out D:\AI\qwen4unc\strata_iq4xs\profile_qwen4.bin
   ```

### Step 2: Pack the Qwen4 DFlash2 Draft Model (`qwen4_dflash2_q4.pack`, 212 MiB)
1. Download `model.safetensors` (~790 MB) and `config.json` from [RadixArk/Qwen4-35B-A3B-Dflash2](https://huggingface.co/RadixArk/Qwen4-35B-A3B-Dflash2) into `D:\AI\qwen4unc\dflash2\`.
2. Pack to `Q4_0` with quantized selector codebooks (`--q4_0 --q4_0-selector` → `212.3 MiB` on disk, **`232 MiB` VRAM**):
   ```powershell
   & $PY D:\AI\qwen4unc\strata\tools\dflash2_pack.py `
       D:\AI\qwen4unc\dflash2\model.safetensors `
       D:\AI\qwen4unc\dflash2\config.json `
       D:\AI\qwen4unc\dflash2\qwen4_dflash2_q4.pack `
       --q4_0 --q4_0-selector
   ```

### Step 3: Build the Wisp v3.3 Thai Head (`wisp_thai_head_q8_0.gguf`)
1. Download `qwen4_thai_activations.gguf` (~9 MB) from [centillex/Qwen4-35B-A3B-TH-GGUF](https://huggingface.co/centillex/Qwen4-35B-A3B-TH-GGUF) into `D:\AI\qwen4unc\wisp\`.
2. Build the 540 MB patched `output.weight` GGUF (~15–30 s, requires only Python + NumPy):
   ```powershell
   & $PY wisp\build_wisp_head.py `
       --activations D:\AI\qwen4unc\wisp\qwen4_thai_activations.gguf `
       --src         D:\AI\qwen4unc\strata_iq4xs\qwen4-iq4xs-trunk40.gguf `
       --out         D:\AI\qwen4unc\strata_iq4xs\wisp_thai_head_q8_0.gguf
   ```

### Step 4: Configure & Launch the Server (CLI or One-Click `.cmd`)
1. Copy `configs/strata_iq4xs.example.json` to `D:\AI\qwen4unc\strata_iq4xs.json` (update paths if placed elsewhere).
2. Launch via PowerShell **or** double-click the `.cmd` launchers in `scripts/`:
   ```powershell
   # Full stack (Strata 0.1.76 + DFlash2 + Wisp Thai + CPU Vision + auto-starts local SearXNG)
   powershell -File scripts\serve_strata.ps1
   # Or double-click: scripts\Start_AI.cmd

   # Without web search (skips SearXNG and runs `wsl --shutdown` to reclaim RAM if already running)
   powershell -File scripts\serve_strata.ps1 -NoSearch
   # Or double-click: scripts\Start_AI_NoSearch.cmd
   ```
3. Run the verification suite (8 Thai prompts + bilingual Chinese control + Vision + 6/6 tool calls):
   ```powershell
   & $PY scripts\verify_wisp_vision.py --image path\to\screenshot.png
   ```

### Step 5 (Optional): Local SearXNG + 500 MB WSL2 Tuning
1. Install SearXNG inside WSL Ubuntu with the included script (installs to `/opt/searxng` + `/opt/searxng-venv` with Python 3.12 via `uv`, writes `/etc/searxng/settings.yml` with JSON search on and DuckDuckGo off — it overwrites that file if you already have one). From the repo folder:
   ```powershell
   wsl -d Ubuntu -u root -- bash searxng/setup.sh
   ```
2. Copy `searxng/` to `D:\AI\searxng\`, create a random secret in `D:\AI\searxng\token.txt` (never commit it!), and set User environment variable `SEARXNG_ADAPTER_KEY` to the same secret.
3. Copy `configs/wslconfig.example` → `C:\Users\<YourUser>\.wslconfig` and `configs/wsl.conf.example` → `/etc/wsl.conf` in Ubuntu, then run `wsl --shutdown`.
4. Add `qwen4local` (`input: [text, image]`) and `web-deepseek-api` (`http://127.0.0.1:8181`) using `configs/dsh-provider.example.yml`.
5. Stop everything cleanly to reclaim 100% RAM & VRAM (e.g., before gaming) — double-click `scripts\Stop_AI.cmd` or run:
   ```powershell
   Get-Process strata, strata-vision -ErrorAction SilentlyContinue | Stop-Process -Force
   powershell -File searxng\stop.ps1
   ```

### Known Pitfalls & Fixes
- **`0.1.76` live API drops to ~51–63 tok/s on 32 GB RAM:** `serve.server` defaults to `--ram-keep-gib 7`, evicting the 15.94 GiB expert arena. Always set **`STRATA_RAM_KEEP_GIB=0`** and **`STRATA_RESIDENT_HEADROOM_GIB=1.5`** (already set in `configs/strata_iq4xs.example.json` and `scripts/serve_strata.ps1`).
- **DFlash2 fails or ignores `--native-head-gguf`:** Always set **`STRATA_DF2_HEAD=native`** and pass **`--draft-tap block-input`** so DFlash2 shares the native Wisp LM head cleanly.
- **`STRATA_NV8211=1` / `STRATA_UBTREE=1` slower on 8 GB `sm_89`:** Both reduced throughput on RTX 4060 Ti (`77.43` / `60.12` vs `79.97 tok/s`) — keep both unset.
- **`native dense: duplicate tensor blk.0.ffn_down_shexp.weight`:** Always pass `--native-dense-gguf` pointing to `qwen4-iq4xs-trunk40.gguf` alongside `--native`.
- **Bundled `expert-profile.bin` rejected:** The default file is `48×512` (Flash-Next); use `scripts/make_qwen4_profile.py` to generate `40×256` for Qwen4.
- **`--native-head-gguf` reports `missing general.architecture`:** The head GGUF must retain `qwen4exp.*` metadata KVs (`wisp/build_wisp_head.py` copies all 61 non-tokenizer KVs verbatim).
- **DeepSeek Harness says `model ... does not declare image input`:** Add `input: [text, image]` under your model in `cordis.patch.yml` (see `configs/dsh-provider.example.yml`) and start a new session.
- **Unsloth `llama.cpp` CUDA 13 silently runs on CPU (13–15 tok/s):** The zip omits `cublas64_13.dll` and `cublasLt64_13.dll`; extract them from the `nvidia-cublas` 13.10 wheel beside `llama-server.exe`.
- **Speed suddenly drops 30–40% after a reboot:** check free RAM before starting (`Get-CimInstance Win32_OperatingSystem`). Auto-start services can steal ~2 GB from the expert arena; set unused ones (e.g. SQL Server Express) to Manual and close heavy apps.
- **Running heavy workloads in WSL2 (e.g., Ghidra / Docker):** Temporarily raise `memory=` in `.wslconfig`, since `wslconfig.example` caps WSL2 at `1GB`.

---

<a id="thai"></a>
# 🇹🇭 เวอร์ชันภาษาไทย (Thai Version)

> ⬆️ [กลับไปด้านบน (English Version)](#english) · [ดูภาพหลักฐานทั้งหมด (Screenshots)](#proof)

รัน **Qwen4-35B-A3B Uncensored (4-bit `IQ4_XS` เต็ม)** พร้อม **Qwen4 CUDA DFlash2 (`Q4_0` กิน VRAM แค่ 232 MiB) + 128K Context + แก้หลุดภาษาจีน (Wisp v3.3 ไทย) + อ่านรูป (CPU Vision กิน VRAM 0 MB) + ค้นเว็บฟรี (SearXNG)** บนคอมบ้านสเปก **RTX 4060 Ti 8 GB + RAM 32 GB + NVMe SSD** ได้ที่ **`80.0 tok/s` บน CLI Code (`95.1 tok/s` ผ่าน Live API)**, **`56.4 tok/s` บน Prose (`53.3 tok/s` ไทย API)**, **`1,393 tok/s` 14k Prefill (10.2 วินาที — เร็วกว่า `llama.cpp` 3.5–5.6× ซึ่งวัดได้ 249–393 tok/s ตามแฟล็ก)** และ **`52 tok/s` ในงาน Coding Agent จริง** โดยเสียค่าใช้จ่าย **0 บาท**

### อัปเดต 2026-12-19: โมเดลหลักเปลี่ยนเป็น Abiray GSQ-RCO Uncensored `Q3_K`

[Abiray/Qwen4-35B-A3B-GSQ-RCO-Uncensored-abliterated-GGUF](https://huggingface.co/Abiray/Qwen4-35B-A3B-GSQ-RCO-Uncensored-abliterated-GGUF) เอา delta ของ OpenUncensored (การ uncensor แบบเดียวกับไฟล์ IQ4_XS ที่ใช้ก่อนหน้า) ใส่ลงใน quant GSQ-RCO ของ ISTA-DASLab ไฟล์ `Q3_K` มีขนาด 17.4 GB แทน 30 GB ทำให้ expert อยู่บน GPU ได้มากขึ้น (1,880-2,000 slot แทน 1,520)

| เซสชันเดียวกัน, engine `0.1.77`, DFlash2 + skip 6 (`bench_strata_api.py` รอบละ 3 ครั้ง) | Code | Prose | Thai | TTFT 14k | Hanzi | Tools | Tasks |
|---|---:|---:|---:|---:|---:|---:|---:|
| **Abiray Q3_K** (รอบ 1 / รอบ 2) | **133.0 / 142.2** | **85.0 / 83.4** | **77.3 / 78.7** | 9.4 s | 0/8 | 6/6, 6/6 | 5/6, 6/6 |
| Abiray IQ3_XXS (รอบ 1 / รอบ 2) | 118.3 / 131.2 | 81.8 / 83.7 | 76.8 / 83.6 | 8.6-9.1 s | 0/8 | 6/6, 6/6 | 5/6, 5/6 |
| IQ4_XS (ตัวหลักเดิม) | 116.1 | 70.4 | 68.2 | 10.0 s | 0/8 | 6/6 | 6/6 |
| ISTA Q3_K ต้นฉบับ (ไม่ uncensored) | 139.7 / 144.4 | 85.4 / 85.9 | 77.8 / 79.4 | 9.3 s | 0/8 | 5/6, 6/6 | 6/6, 6/6 |

- ความเร็วแกว่งระหว่างรอบราว ±8-15 tok/s จึงควรอ่านว่า "Q3_K เร็วกว่า IQ4_XS ราว 15-20%" ไม่ใช่ตัวเลขแม่นยำ
- ต่างจาก GSQ IQ3_XXS ที่ลองเมื่อ 2026-12-10 ตรงที่ `Q3_K` ไม่ตอบว่า "I can't access files" ในรอบที่วัด
- **การจูนบนเครื่องนี้:** มีแค่ `--prefill 4096` ที่ช่วย (TTFT 14k จาก 9.5 s เหลือ 7.2-7.6 s ใน 6 รอบ, 8.9 s ในรอบยืนยัน) ส่วน `--expert-cache` และ `STRATA_RESIDENT_HEADROOM_GIB` ไม่เปลี่ยนจำนวน slot (engine คำนวณ cache เอง), `--spec 6/10` กับ `--draft-conf 0.25/0.45` ต่างกันไม่เกินช่วงสุ่ม และ `STRATA_ROUTE_TAIL_SKIP=8` ช้ากว่า 6 ในงานโค้ด
- **งานจริงใน DeepSeek Harness** (งาน Pokémon Explorer เดิม, DSH รุ่นใหม่ที่พยายามตรวจงานด้วย browser / computer use ด้วย): `npm run build` ผ่านที่ step 21 ใช้เวลา **8 นาที 35 วินาที** ทั้งงานยาว 41 step / 13 นาที 47 วินาที เพราะ DSH เสียเวลาราว 5 นาทีกับการตรวจผ่าน browser และ computer use ที่ล้มเหลว (ยังไม่ได้จับคู่ส่วนขยายเบราว์เซอร์, ไม่ได้อนุญาตแอป) DSH แสดง 60 tok/s และ TTFT 2.1 s (รอบ IQ4_XS: 75 tok/s, 3.8 s, ~9 นาที ไม่มีช่วงตรวจนี้)
- ยังไม่ได้ตรวจ: การปฏิเสธคำขอ (Abiray แจ้งว่าอาจยังมีปฏิเสธอ่อน ๆ บ้าง), งานยาวเกิน 100 step
- **ชื่อโมเดล** ที่ Strata ให้บริการเปลี่ยนเป็น `qwen4-35b-gsq-q3k` (เดิม `qwen4-35b-iq4xs`) ต้องแก้ model id ใน profile ของ DSH ด้วย (ดู [`configs/dsh-provider.example.yml`](configs/dsh-provider.example.yml)) ส่วน [`scripts/serve_strata.ps1`](scripts/serve_strata.ps1) จะเปิด `gsq\aq3k\strata.json` เป็นค่าเริ่มต้น ถ้าจะใช้ IQ4_XS แบบเดิมให้ใส่ `-Config <BaseDir>\strata_iq4xs.json`
- สร้างไฟล์ด้วย [`scripts/build_gsq_q3k.ps1`](scripts/build_gsq_q3k.ps1) (ดาวน์โหลด, `qwen4_split_gguf.py`, `iq_pack.py --compat-bf16`, Wisp head ผ่าน [`wisp/build_head_q6k.py`](wisp/build_head_q6k.py), profile) แล้วใช้ [`configs/strata_gsq_q3k.example.json`](configs/strata_gsq_q3k.example.json) config นี้อ่าน n-gram table จากไฟล์ IQ4_XS เดิม (`--ple-gguf`) จึงต้องเก็บไฟล์นั้นไว้ หรือโหลด `ngram/Qwen4-35B-A3B-ngram-Q8_0.gguf` (21.8 GB) จาก repo ของ Abiray แล้วชี้ `--ple-gguf` ไปที่ไฟล์นั้นแทน

**ลองเพิ่มเมื่อ 2026-12-19 แต่ไม่ใช้:** Strata `0.2.34` (engine `0.1.84`) ติดตั้งแยกโฟลเดอร์ ใช้ config เดียวกัน decode ช้ากว่า engine `0.1.77` ราว 20-40% (code 69-89 เทียบ 109-110 tok/s), [Magnitude](https://github.com/magnitudedev/magnitude) `0.3.25` รันไฟล์ IQ4_XS เดียวกันได้ 16-18 tok/s ด้วย MTP ของมัน และ 6-8 tok/s ด้วย DFlash2 ของมัน

### อัปเดต 2026-12-10: engine `0.1.77` (ติดตั้งแบบผสม)

ใช้เฉพาะ **ไฟล์ engine** จาก `0.1.77` (`strata.exe`, `strata-vision.exe`, `strata-q4-lite.exe` + DLL จาก Release `v0.2.29`) ส่วน Python wrapper (`serve/`, `strata_control/`) ยังเป็น `0.1.76`

| เซสชันเดียวกัน ปิดโปรแกรมอื่นแล้ว (`bench_strata_api.py` รอบละ 3 ครั้ง) | Code | Prose | ไทย | TTFT 14k |
|---|---:|---:|---:|---:|
| engine `0.1.76` | 90.3 | 60.6 | 58.3 | 10.0 s |
| engine `0.1.77` | **100.8** | **64.8** | **61.6** | 10.0 s |

วัดรอบเดียวต่อ engine คลาดเคลื่อนราว 5% จึงถือว่าเร็วขึ้นเล็กน้อย ตรวจซ้ำบน `0.1.77`: หลุดจีน `0/8`, Tool `6/6`, งานโจทย์ `5/6` (เท่าเดิม), Vision ใช้ได้
**แก้ไขข้อมูล (วันเดียวกัน):** ตอนแรกผมคิดว่า wrapper `0.1.77` / แอป `0.2.29` ตัด `--draft dflash2` ของ DFlash2 pack ที่แพ็กเอง สาเหตุจริงคือคีย์ `"mtp": false` ใน config ของผม: wrapper `0.1.77` จะลบ flag draft ทิ้งเมื่อเจอคีย์นี้ ทั้งที่ log ยังบอกว่า "DFlash2 alone" (issue ต้นทาง Niko1221/Strata#8954) เมื่อลบ `"mtp": false` ออก wrapper `0.1.77` ส่ง flag DFlash2 ครบ และเทียบสลับกับ wrapper `0.1.76` (engine และ config เดียวกัน รอบละ 2 ครั้ง) ได้ผลเท่ากันภายในค่าคลาดเคลื่อน (Code ราว 99 เทียบ 104 tok/s, Prose ราว 61 เทียบ 60-62) การติดตั้งแบบผสมด้านล่างยังใช้ได้และเป็นแบบที่ผมใช้ ส่วน wrapper `0.1.77` เต็มรูปแบบก็ใช้ได้ถ้าลบคีย์นั้นออก

### `STRATA_ROUTE_TAIL_SKIP=6` (ต้องเปิดเอง, มีการสูญเสีย, ตอนนี้เป็นค่าหลัก)

เจอในโพสต์ r/LowEndLocalAI เป็น `=0` ซึ่งแปลว่า **ปิด** (engine บอกเอง) ค่า `N > 0` จะข้าม expert ที่พลาดแคช เมื่อทุก token ใน verify window เลือกมันที่อันดับ `N` หรือต่ำกว่า คำตอบจึงอาจต่างไปเล็กน้อย ไม่ bit-exact

| เซสชันเดียวกัน engine `0.1.77` (`bench_strata_api.py` รอบละ 3 ครั้ง) | Code | Prose | ไทย | TTFT 14k |
|---|---:|---:|---:|---:|
| ปกติ | 97.4 | 64.0 | 58.6 | 9.4 s |
| `STRATA_ROUTE_TAIL_SKIP=6` | **112.1** | **71.1** | **65.3** | 10.0 s |

เมื่อเปิด: หลุดจีน `0/8`, Tool `6/6`, งานโจทย์ `6/6` ทดสอบจริงด้วย DeepSeek Harness (สร้างเว็บ Pokémon Explorer, 1 turn / 29 steps, 1.3M token, cache hit 96%): **75 tok/s**, TTFT 3.8 s, `npm run build` ผ่าน (รอบ 52 tok/s ก่อนหน้าเป็นงานอื่น 44 steps จึงไม่ใช่การเทียบแบบควบคุมตัวแปร) ตรวจแค่ชุดสั้นกับงาน agent 29 steps หนึ่งรอบ ยังไม่ได้ทดสอบงานยาว 100+ steps ถ้าจะปิด ให้ลบบรรทัด env ออกจาก config

### ลองแล้วไม่ใช้ (2026-12-10, engine `0.1.77`, เซสชันเดียวกัน รอบละ 3 ครั้ง)

| ชุดที่ทดสอบ | Code | Prose | ไทย | Tool call |
|---|---:|---:|---:|---:|
| **IQ4_XS + DFlash2 + skip 6 (ค่าหลัก)** | 112.1 | 71.1 | 65.3 | **6/6 นิ่ง** |
| IQ4_XS + MTP ตัวใหม่ ไม่เปิด skip | 79.3 | 58.5 | 65.9 | - |
| GSQ-RCO IQ3_XXS (ISTA ต้นฉบับ) + DFlash2 + skip 6 | **113.9** | **78.2** | **73.9** | 5/6, 4/6 |
| ตัวเดียวกัน MTP ในตัว (`blk.40`) + skip 6 | 89.6 | 76.8 | 74.9 | 6/6, 5/6 |
| GSQ-RCO IQ3_XXS (alesha uncensored) + DFlash2 + skip 6 | 100.8 | 75.9 | 73.0 | 4/6 ถึง 6/6 |

- **MTP บน IQ4_XS** ใช้ได้ แต่กิน VRAM ~0.9 GB (DFlash2 pack ~0.23 GB) expert cache เลยเหลือ 1,080 ช่อง (จาก 1,520) Code/Prose ช้าลง 20-30%
- **GSQ IQ3_XXS** เร็วกว่าใน benchmark ด้าน prose/ไทย แต่บางรอบตอบว่า "เข้าถึงไฟล์ไม่ได้" แทนการเรียก tool ตัวต้นฉบับที่ไม่ใช่ uncensored ก็เป็นเหมือนกัน แปลว่าไม่ใช่เพราะ uncensor และในงานจริงของ DeepSeek Harness (งาน Pokémon Explorer เดียวกัน) ช้ากว่า: **60 tok/s, 11m52s** เทียบ **75 tok/s, ~9 นาที** ของค่าหลัก
- ไม่ได้ลองย้าย KV cache ไป RAM (KV เป็น `q4_0` บน GPU และเล็กอยู่แล้ว)

> **อัปเดตล่าสุด (Strata Engine `0.1.76` + Qwen4 DFlash2 `Q4_0`):** ทดสอบงานจริงใน **DeepSeek Harness** แบบโหลดทั้ง **`superpowers` + `ui-ux-pro-max` พร้อมกัน และเปิด Chrome ค้างไว้ 3 แท็บ** บนแรม 32 GB — สร้างเว็บ `Pokémon Explorer` + แคปเทสต์โหมดมืดกับ Modal Charizard เองครบจบใน **2 turns · 44 steps (`12m22s` LLM · `3m31s` Tool · 2.1M tokens · Cache hit 96% · Context 47%)** วิ่งนิ่งที่ **`52 tok/s`**, Avg TTFT **`3.3s`** (**เร็วขึ้น +30%** จาก Strata `0.1.74` เดิม `40 tok/s / 4.4s` และ **เร็วกว่า Unsloth `llama.cpp` + MTP Q4 (`12–16 tok/s`) ถึง 3.2×–4.3×!**)

---

## ตารางเปรียบเทียบทุกวิธีที่ทดลองจริง

> เครื่องทดสอบฝั่ง Local PC: **Intel i5-13500 · RAM 32 GB DDR5-4000 (4×8 GB) · RTX 4060 Ti 8 GB · NVMe SSD · Windows 11**

### 1) Local PC (ฟรี 100%)

| วิธี / Engine | ความละเอียด | Code (t/s) | Prose (t/s) | Prefill 14k | สรุป / หมายเหตุ |
|---|---|---:|---:|---:|---|
| **🏆 Strata `0.1.76` + DFlash2 (`--spec 8 --draft-conf 0.35`)**<br>*วิธีหลัก: Wisp ไทย + CPU Vision + `RAM_KEEP_GIB=0`* | 4-bit `IQ4_XS` เต็ม<br>+ DFlash2 `Q4_0` 212 MiB<br>+ Wisp `Q8_0` 540 MB | **80.0** *(AL 3.76)*<br>Live API: **95.1**<br>*(Agent: **52**)* | **56.4** *(AL 1.98)*<br>ไทย API: **53.3** | **1,393 t/s**<br>*(10.2 s)* | **ดีที่สุดโดยรวม** · แรงขึ้น +87% CLI / +30% Agent · 14k decode **53.4 t/s** · 128K · Vision 0 VRAM · หลุดจีน 0/8 · Tool 6/6 |
| Strata `0.1.76` + DFlash2 (`--spec 6 --draft-conf 0.35`) | 4-bit `IQ4_XS` + DFlash2 `Q4_0` | 66.2 *(AL 3.44)* | 57.7 *(AL 1.97)* | 1,271 t/s<br>*(11.2 s)* | ทางเลือกเน้น **Decode ที่บริบท 14k เร็วสุด (`60.0 t/s`, AL 2.60)** |
| Strata `0.1.76` + DFlash2 (`--spec 8 --draft-conf 0.25`) | 4-bit `IQ4_XS` + DFlash2 `Q4_0` | 67.0 | **64.6** *(AL 2.03)* | — | Prose สั้นเร็วสุด |
| Strata `0.1.74` / `0.1.76` Plain (`--prefill 2048`, ไม่มี DFlash2) | 4-bit `IQ4_XS` + Wisp `Q8_0` | 42.8–44.6<br>*(104-step: **40**)* | 41.6–45.3 | **1,397 t/s**<br>*(10.2 s)* | สูตรหลักเดิมก่อน DFlash2 · เสถียร ผ่าน Superpowers 104 steps |
| Strata `0.1.74` Plain (`--prefill 1024`, ไม่มี DFlash2) | 4-bit `IQ4_XS` เต็ม | 44.6 | 41.6 | 981 t/s<br>*(14.5 s)* | Plain 14k decode **43.2 t/s** (เทียบ 32.8 t/s ที่ `--prefill 2048`) |
| Strata GGUF + MTP `Q8_0` | 4-bit + MTP 2.0 GB | 26.9–31.4 | — | — | ❌ ไม่คุ้มบน 8 GB (MTP กิน VRAM ~2.1 GB แคชหดเหลือ 280 slots) |
| Strata `SC117 Compact` (`--spec 1`) | 2.13 bpw (11.5 GB) | 51.0 | 29.5–29.8 | 542–715 t/s<br>*(19.9–26.3 s)* | โดน `IQ4_XS` 4-bit + DFlash2 แซงขาดทั้งความเร็วและความคมแล้ว |
| Strata `SC117 Balanced` / `Ultra` | 4.85 / 6.21 bpw (22.6 / 28.1 GB) | 13.8 / 8.95 | — | — | ❌ แรม 32 GB ล็อกไม่พอ (spill SSD 17.7–59.9 GiB / 512 tok) |
| `llama.cpp` จูนแล้ว (`-t 6 -tb 14`, MTP Q4) | 4-bit `IQ4_XS` + 1.27 GB | 34.5 *(warm 42–46)*<br>*(DSH Agent: **12–16**)* | 29.6 *(warm 37–39)* | 249 t/s<br>*(57.5 s)* | Fallback (`serve_llamacpp.ps1`) · Prefill ช้ากว่า **3.5–5.6×** (วัดได้ 249–393 t/s), Agent ช้ากว่า **3.2–4.3×** |
| `llama.cpp` เดิม (`-t 14`, MTP Q8) | 4-bit `IQ4_XS` + 2.02 GB | 29.3 | 26.1 | 246 t/s<br>*(58.1 s)* | ช้ากว่าหลังจูน `-t 6 -tb 14` + MTP `Q4_K_M` 13–18% |

- **Decode ที่บริบท 14k:** `llama.cpp` ~23–25 t/s · `Strata Plain` 32.8–43.2 t/s · **`Strata 0.1.76 + DFlash2` `53.4–60.0 t/s`!**
- **ผลเทสต์ Flag เสริมของ `0.1.76` บน RTX 4060 Ti 8 GB (`sm_89`):** `STRATA_NV8211=1` ได้ `77.43 t/s` และ `STRATA_UBTREE=1` ได้ `60.12 t/s` — ช้ากว่าค่าปกติ (`79.97 t/s`) ทั้งคู่ จึงแนะนำให้ **ปิดไว้**
- **ข้อจำกัดที่พบ:** `llama.cpp` บน Windows 8 GB VRAM ถ้าตั้ง `-ub >= 1024` หรือ `--n-cpu-moe <= 36` จะเกิด WDDM spill ความเร็วตกครึ่ง
- **สิ่งที่ลองแล้วไม่ช่วย (ทดสอบ 2026-12-08 ด้วยชุดวัดผ่าน API เดียวกัน รอบละ 3 ครั้ง):** ย้ายสายจอไปใช้ iGPU ของ Intel ทำให้ VRAM ว่างขึ้น ~900 MB แต่ Strata `0.1.76` ยังใช้ expert cache **1,520 ช่อง** เท่าเดิม (แม้สั่ง `--expert-cache 3200`) ความเร็วจึงไม่เพิ่ม (โค้ด 77–87 เทียบ 87–90 tok/s อยู่ในช่วงแกว่งปกติ) ส่วนการเอา `--expert-cache-per-layer` ออกได้แค่ 1,536 ช่อง และร้อยแก้วตกเหลือ **16.9 tok/s** — ต้องเปิดแฟล็กนี้ไว้
- **ข้อจำกัดจริงคือ RAM ของเครื่อง:** หลังรีบูต โปรแกรมที่เปิดเองตอนบูต (SQL Server Express 2 ตัว + service อื่น ~2 GB) ทำให้ expert ใน RAM หดจาก **16,320 เหลือ 14,193 MiB** และความเร็วตก **33–40%** ควรให้ RAM ว่าง ~20 GB ก่อนเปิดโมเดล (ตั้ง service ที่ไม่ใช้ เช่น SQL Server เป็น Manual แล้วกลับมาเต็มความเร็ว: โค้ด 90.1 / ร้อยแก้ว 58.5 / ไทย 52.9 tok/s, รอ token แรกที่ 14k 10.3 วิ) การอัปเกรดที่คุ้มที่สุดต่อจากนี้คือ RAM (เช่น 2×32 GB DDR5 แทน 4×8 GB ที่รันได้แค่ 4000 MT/s)

### 2) เทียบกับ Google Colab (ตัดสินใจว่าเมื่อไหร่ควรใช้เครดิต)

| GPU / วิธีบน Colab | Quant / Engine | Code (t/s) | Prose (t/s) | Prefill | หมายเหตุ |
|---|---|---:|---:|---:|---|
| **L4 (24 GB)** — `llama.cpp` + MTP Q4 (`-Ncm 6`) | `IQ4_XS` + Vision + 128K | 50.2 | 40.0 | ~2,200 t/s | ~2.3 units/ชม. — **เครื่องบ้านฟรี `0.1.76` + DFlash2 แซง Colab L4 ไปแล้ว (`80–95` vs `50.2` Code, `56` vs `40` Prose)!** หมายเหตุ: เทียบคนละ engine (Strata + DFlash2 กับ `llama.cpp` + MTP) ไม่ได้แปลว่า 4060 Ti แรงกว่า L4 |
| **A100 (40 GB)** — `Strata` (`cuda12`) | `Balanced` Plain / MTP `K=2` | 118.6 / 167.2 | 110.0 / 128.7 | สูง | โหลด ~8 s (ต้องใช้ build `cuda12` เพราะ `cuda13` ไม่มี `sm_80`) |
| **A100 (40 GB)** — `vLLM W4A16 + DFlash2` *(RAM)* | W4A16 Uncensored + DFlash2 | **358**<br>*(4-stream: 965)* | **158** | **~7,000 t/s**<br>*(123k ใน 17 s)* | **เร็วสุด** — คุ้มจ่ายเฉพาะงานที่ต้องการ 350+ t/s หรือรันหลายแชทพร้อมกัน |

### 3) เทียบกับ Atomic Engine (เครื่องเดียวกัน, 2026-12-08)

[Atomic Chat](https://github.com/AtomicBot-ai/Atomic-Chat) โฆษณาว่ารัน Qwen4-35B บน RTX 4060 Ti ได้ 74.2 tok/s และ "เร็วกว่า llama.cpp กับ Strata สูงสุด 3 เท่า" เราจึงลองรัน engine ที่เขาแจก (`strata-poly` 0.1.66-r3, Windows CUDA 13) บนเครื่องนี้ ด้วยชุดวัดผ่าน API เดียวกัน (รอบละ 3 ครั้ง, 512 token, ปิด thinking, นับหลัง token แรก) และ prompt ไทย 8 ข้อชุดเดียวกันเพื่อตรวจอักษรจีน:

| Engine / ไฟล์ | Code (t/s) | Prose (t/s) | ไทย (t/s) | รอ token แรก 14k | หลุดอักษรจีน |
|---|---:|---:|---:|---:|---:|
| **สูตรนี้:** Strata `0.1.76` + DFlash2, `IQ4_XS` + หัว Wisp | **90.1** | 58.5 | 52.9 | **10.3 s** | **0/8** |
| Atomic Engine, AtomicChat Uncensored `AD-IQ3_S` (31 GB, MTP ฝังในไฟล์) | 66.7 *(รอบอุ่น 68–71)* | **63.1** | **68.1** | 11.4 s | 4/8 |
| Atomic Engine, ไฟล์ `IQ4_XS` เดียวกัน (ไม่มี draft: รับเฉพาะ MTP ที่ฝังในไฟล์ GGUF) | 48.1 | 48.5 | 53.3 | 11.3 s | — |

- ตัวเลขของ Atomic เป็นของจริง (รอบอุ่น 68–71 เทียบกับที่โฆษณา 74.2) และเร็วกว่าในร้อยแก้วกับภาษาไทย แต่ใช้ไฟล์ 3 บิต, คำตอบไทยหลุดอักษรจีนครึ่งหนึ่ง และงานโค้ดช้ากว่า 26%
- "เร็วกว่า 3 เท่า" เทียบกับ llama.cpp ค่าเริ่มต้น และ Strata `0.1.74` คนละไฟล์ที่ไม่ได้เปิด DFlash2 (ตามเงื่อนไขการทดสอบของเขา) ยังไม่ได้เทียบ tool call และงาน agent

---

## ทำไมวิธีนี้ถึงแรง `80–95 tok/s` (งานจริง `52 tok/s`) บน 8 GB VRAM + 32 GB RAM?

1. **Qwen4 CUDA DFlash2 (`Q4_0`, 212 MiB / กิน VRAM แค่ `232 MiB`):** Strata Engine `0.1.76` (รวม commit `61c21fe` ใน build `f0ba0f79a3`) ปลดล็อก Qwen4 (`N=2048, NH=16, NKV=2`) แล้ว ต่างจาก MTP `Q8_0` ที่กิน VRAM 2.1 GB จนแคชพัง — DFlash2 `Q4_0` + `--q4_0-selector` กิน VRAM แค่ **`232 MiB`** เหลือที่ให้ Expert Cache ถึง **`1,700` slots** (`~459–500 MiB` free VRAM) ดัน CLI Code พุ่ง **+87%** (`42.8` → **`80.0`**, Live API **`95.1 tok/s`**) และดันงาน Coding Agent จริงพุ่ง **+30%** (`40` → **`52 tok/s`**, TTFT ลดจาก `4.4 s` → **`3.3 s`**)
2. **`STRATA_RAM_KEEP_GIB=0` + `STRATA_RESIDENT_HEADROOM_GIB=1.5` (จุดเปลี่ยนสำคัญใน `0.1.76`!):** เซิร์ฟเวอร์ `0.1.76` ตั้งค่าเริ่มต้นกันแรมไว้ 7 GiB (`--ram-keep-gib 7`) ทำให้เครื่องแรม 32 GB หลุดจาก full RAM arena และความเร็วผ่าน API ตกเหลือ ~51–63 tok/s — พอตั้ง `STRATA_RAM_KEEP_GIB=0` ปุ๊บ Live OpenAI API Code พุ่งไป **`95.1 tok/s`** และรัน DSH จริงได้นิ่ง **`52 tok/s`** แม้เปิด **Chrome 3 แท็บ** ค้างไว้
3. **`--ple-io direct` (ปลดล็อก RAM 10.7 GiB):** Qwen4-35B-A3B มีตาราง Per-Layer Embedding / Engram ขนาด **10.7 GiB** Flag `--ple-io direct` ให้อ่าน PLE จาก NVMe โดยตรง (ใช้เวลาเพียง **0.9–11 ms** ต่อรอบ) ทำให้ RAM 32 GB เหลือพอเก็บ MoE Experts 4-bit (`IQ4_XS`) ทั้ง **15.94 GiB** โดยไม่เกิด SSD thrashing
4. **ดัน Expert Cache บน VRAM ให้สุด (`--kv q4_0 --kv-grow --expert-cache 1700 --expert-cache-per-layer`):** บีบ KV Cache เป็น `q4_0` แบบโตตามจริง ทำให้ยัด hot experts ลง RTX 4060 Ti 8 GB ได้ **`1,700` slots** คู่กับ DFlash2 `Q4_0` (ถ้าไม่เปิด DFlash2 ใช้ `1920`) โดยยังเหลือ VRAM ~450–500 MiB ไม่ล้น WDDM
5. **`--prefill 2048`:** ดันความเร็ว Prefill 14k tokens จาก `249–393 tok/s` (`llama.cpp`) → **`1,393 tok/s` (10.2 s)** และทำให้ Agent มี Avg TTFT เพียง **`3.3s`** (Cache hit 96%)
6. **CPU Vision (`gpu: false, threads: 12`):** รัน `strata-vision.exe` + `mmproj-BF16` บน CPU — **กิน VRAM 0 MB** ไม่ไปแย่ง DFlash2 หรือ expert cache และอ่านภาพสกรีนช็อตภาษาไทยจบใน **~12.5 วินาที**
7. **Wisp v3.3 ไทย (`wisp/build_wisp_head.py`) — แก้หลุดจีน 0/8 ใช้งานร่วมกับ DFlash2 ได้เลย:**
   - พอร์ตสูตร **Rank-3 Ridge (`lambda=16000`) + Thai/Hanzi/Foreign token mask** จาก `centillex/Qwen4-35B-A3B-TH-GGUF` เป็น Python/NumPy ล้วนๆ
   - แพตช์เฉพาะ `output.weight` (`Q8_0`, 540 MB) พร้อมคัดลอก `qwen4exp.*` metadata KVs ครบ 61 ตัว เพื่อ mount ผ่าน `--native-head-gguf` คู่กับ `STRATA_DF2_HEAD=native` โดยไม่ต้องเขียนทับไฟล์ GGUF 32 GB
   - ผลตรวจบน `0.1.76` + DFlash2: **0/8 หลุดอักษรจีน** (ชุดทดสอบเล็กแค่ 8 ข้อ ไม่ได้รับประกันว่าจะไม่หลุดเลย), แปลภาษาจีนตามสั่งได้ปกติ (`สวัสดี (你好) ขอบคุณ (谢谢)`), และ Tool Calling ผ่าน **6/6** (60–84 tok/s)
8. **SearXNG + จูน WSL2 ลดแรมจาก 1.68 GB → 500 MB:**

| ขั้นตอนจูน WSL2 (สำหรับ SearXNG Web Search) | RAM `vmmemWSL` บน Windows | RAM `used` ใน Ubuntu | Windows Free RAM |
|---|---:|---:|---:|
| เดิม (ไม่จูน, `systemd=true`, WSLg เปิด) | 1,679 MB | 724 MB | 1.54 GB |
| ปิด `systemd=false` + `.wslconfig` `memory=1GB` + `autoMemoryReclaim=gradual` | 973 MB | 499 MB | 3.53 GB |
| **+ ปิด WSLg (`guiApplications=false`)** | **647 MB** *(หดเหลือ **500.3 MB** ตอน idle!)* | **316 MB** *(Swap 0 MB)* | **4.37 GB** |

---

## วิธีติดตั้งและใช้งานทีละขั้นตอน (Windows + CUDA 13)

> ตัวอย่างด้านล่างใช้โฟลเดอร์หลัก `D:\AI\qwen4unc` (ปรับเป็นพาร์ทิชัน NVMe ของคุณได้ทุกที่)

### ขั้นที่ 1: เตรียม Strata Engine (ไฟล์ `0.1.77` + wrapper `0.1.76`) & โมเดลหลัก
1. จาก [Niko1221/Strata](https://github.com/Niko1221/Strata) ดาวน์โหลดแล้วแตก **ตามลำดับนี้** ไว้ที่ `D:\AI\qwen4unc\strata\`:
   1. `strata-control-0.1.76-windows-x86_64.zip` (Release `v0.2.28`): Python wrapper (`serve/`, `strata_control/`) ในที่นี้คงไว้ที่ `0.1.76` ส่วน wrapper `0.1.77` ก็ใช้ได้ ถ้าลบ `"mtp": false` ออกจาก run config (ถ้ามีคีย์นี้ มันจะตัด `--draft dflash2` ทิ้งเงียบ ๆ ดูหัวข้อแก้ไขข้อมูลด้านบน)
   2. `strata-q4-lite-0.1.77-windows-x86_64-cuda-cuda13.tar.gz` (Release `v0.2.29`): แตกทับ เพื่อให้ `strata.exe`, `strata-vision.exe`, `strata-q4-lite.exe` และ DLL เป็น `0.1.77` (เร็วขึ้นราว 6-12% ดูหัวข้ออัปเดต 2026-12-10) เช็กด้วย `strata.exe --version` ต้องขึ้น `0.1.77`
2. ดาวน์โหลดไฟล์โมเดลไว้ที่ `D:\AI\qwen4unc\models\`:
   - `OpenUncensored_Qwen4-35B-A3B-Uncensored-IQ4_XS.gguf` (~30 GB, จาก `bartowski/OpenUncensored_Qwen4-35B-A3B-Uncensored-GGUF`)
   - `mmproj-Qwen4-35B-A3B-Uncensored-BF16.gguf` (~861 MB, สำหรับ Vision — โหลดจาก [OpenUncensored/Qwen4-35B-A3B-Uncensored-GGUF](https://huggingface.co/OpenUncensored/Qwen4-35B-A3B-Uncensored-GGUF) **ไม่ใช่** repo ของ bartowski ที่ชื่อไฟล์ mmproj ต่างกัน)
3. แตกไฟล์ GGUF เป็น Trunk 40 layers + Pack metadata (ระบบจะสร้าง `pack\tokenizer\` ให้อัตโนมัติ):
   ```powershell
   $PY = "D:\AI\qwen4unc\strata\python\python.exe"
   & $PY D:\AI\qwen4unc\strata\tools\qwen4_split_gguf.py `
       --gguf D:\AI\qwen4unc\models\OpenUncensored_Qwen4-35B-A3B-Uncensored-IQ4_XS.gguf `
       --out  D:\AI\qwen4unc\strata_iq4xs\qwen4-iq4xs-trunk40.gguf

   & $PY D:\AI\qwen4unc\strata\tools\iq_pack.py `
       --gguf D:\AI\qwen4unc\strata_iq4xs\qwen4-iq4xs-trunk40.gguf `
       --out  D:\AI\qwen4unc\strata_iq4xs\pack `
       --compat-bf16
   ```
4. สร้างไฟล์ Expert Profile สำหรับ Qwen4 (`40×256`):
   ```powershell
   & $PY scripts\make_qwen4_profile.py --out D:\AI\qwen4unc\strata_iq4xs\profile_qwen4.bin
   ```

### ขั้นที่ 2: แพ็ก Qwen4 DFlash2 (`qwen4_dflash2_q4.pack`, 212 MiB)
1. ดาวน์โหลด `model.safetensors` (~790 MB) และ `config.json` จาก [RadixArk/Qwen4-35B-A3B-Dflash2](https://huggingface.co/RadixArk/Qwen4-35B-A3B-Dflash2) ไว้ที่ `D:\AI\qwen4unc\dflash2\`
2. แพ็กเป็น `Q4_0` พร้อม quantize selector (`--q4_0 --q4_0-selector` → ไฟล์ `212.3 MiB`, ใช้ VRAM แค่ **`232 MiB`**):
   ```powershell
   & $PY D:\AI\qwen4unc\strata\tools\dflash2_pack.py `
       D:\AI\qwen4unc\dflash2\model.safetensors `
       D:\AI\qwen4unc\dflash2\config.json `
       D:\AI\qwen4unc\dflash2\qwen4_dflash2_q4.pack `
       --q4_0 --q4_0-selector
   ```

### ขั้นที่ 3: สร้าง Wisp ไทย (`wisp_thai_head_q8_0.gguf`)
1. ดาวน์โหลด `qwen4_thai_activations.gguf` (~9 MB) จาก `centillex/Qwen4-35B-A3B-TH-GGUF` ไว้ที่ `D:\AI\qwen4unc\wisp\`
2. รันสคริปต์สร้างหัวโมเดลภาษาไทย (ใช้เวลา ~15–30 วินาที, ใช้แค่ Python + NumPy):
   ```powershell
   & $PY wisp\build_wisp_head.py `
       --activations D:\AI\qwen4unc\wisp\qwen4_thai_activations.gguf `
       --src         D:\AI\qwen4unc\strata_iq4xs\qwen4-iq4xs-trunk40.gguf `
       --out         D:\AI\qwen4unc\strata_iq4xs\wisp_thai_head_q8_0.gguf
   ```

### ขั้นที่ 4: ตั้งค่า Config & สตาร์ทเซิร์ฟเวอร์ (PowerShell หรือดับเบิลคลิก `.cmd`)
1. คัดลอก `configs/strata_iq4xs.example.json` ไปที่ `D:\AI\qwen4unc\strata_iq4xs.json` (แก้ path หากวางไว้ไดรฟ์อื่น)
2. สตาร์ทเซิร์ฟเวอร์ (`http://127.0.0.1:8098/v1`) ผ่านคำสั่งหรือดับเบิลคลิกไฟล์ `.cmd` ใน `scripts\`:
   ```powershell
   # รันครบชุด (Strata 0.1.76 + DFlash2 + Wisp ไทย + Vision + เปิด SearXNG ให้อัตโนมัติ)
   powershell -File scripts\serve_strata.ps1
   # หรือดับเบิลคลิก: scripts\Start_AI.cmd

   # รันแบบไม่ใช้เว็บเสิร์ช (ข้าม SearXNG และสั่ง wsl --shutdown คืนแรมทันทีถ้าเปิดค้างอยู่)
   powershell -File scripts\serve_strata.ps1 -NoSearch
   # หรือดับเบิลคลิก: scripts\Start_AI_NoSearch.cmd
   ```
3. ทดสอบคุณภาพทั้งหมด (Hanzi leak 0/8 + Bilingual + Vision + Tool calls 6/6):
   ```powershell
   & $PY scripts\verify_wisp_vision.py --image path\to\screenshot.png
   ```

### ขั้นที่ 5 (ตัวเลือกเสริม): ตั้งค่า Local SearXNG + จูน WSL2 เหลือ ~500 MB
1. ติดตั้ง SearXNG ใน WSL Ubuntu ด้วยสคริปต์ที่แถมมา (ลงที่ `/opt/searxng` + `/opt/searxng-venv` ใช้ Python 3.12 ผ่าน `uv` และเขียน `/etc/searxng/settings.yml` ที่เปิด JSON และปิด DuckDuckGo — ถ้ามีไฟล์เดิมจะถูกเขียนทับ) รันจากโฟลเดอร์ repo:
   ```powershell
   wsl -d Ubuntu -u root -- bash searxng/setup.sh
   ```
2. คัดลอกโฟลเดอร์ `searxng/` ไปไว้ที่ `D:\AI\searxng\` และสร้างรหัสลับสุ่มใน `D:\AI\searxng\token.txt` (ห้าม commit!) แล้วตั้ง User Environment Variable ชื่อ `SEARXNG_ADAPTER_KEY` ให้ตรงกัน
3. นำ `configs/wslconfig.example` ไปวางที่ `C:\Users\<YourUser>\.wslconfig` และ `configs/wsl.conf.example` ไปวางที่ `/etc/wsl.conf` ใน Ubuntu แล้วรัน `wsl --shutdown`
4. เพิ่ม provider `qwen4local` (`input: [text, image]`) และ `web-deepseek-api` (`http://127.0.0.1:8181`) ตามตัวอย่างใน `configs/dsh-provider.example.yml`
5. เมื่อต้องการปิดทั้งหมดเพื่อเล่นเกม / คืน RAM & VRAM 100% — ดับเบิลคลิก `scripts\Stop_AI.cmd` หรือรัน:
   ```powershell
   Get-Process strata, strata-vision -ErrorAction SilentlyContinue | Stop-Process -Force
   powershell -File searxng\stop.ps1
   ```

### ปัญหาที่พบบ่อย & วิธีแก้ (Known Pitfalls)
- **`0.1.76` รันผ่าน API แล้วตกเหลือ ~51–63 tok/s บนแรม 32 GB:** ค่าเริ่มต้น `--ram-keep-gib 7` กันแรมไว้จน expert arena `15.94 GiB` หลุดจาก RAM — ต้องตั้ง **`STRATA_RAM_KEEP_GIB=0`** และ **`STRATA_RESIDENT_HEADROOM_GIB=1.5`** (ตั้งไว้ให้แล้วใน `configs/strata_iq4xs.example.json` และ `scripts/serve_strata.ps1`)
- **DFlash2 ไม่ใช้หัว Wisp ไทยหรือ error:** ต้องตั้ง **`STRATA_DF2_HEAD=native`** และส่ง **`--draft-tap block-input`** คู่กับ `--native-head-gguf`
- **`STRATA_NV8211=1` / `STRATA_UBTREE=1` ช้าลงบนการ์ด 8 GB (`sm_89`):** เทสต์แล้วได้ `77.43` / `60.12` (ช้ากว่า `79.97 tok/s`) แนะนำไม่ต้องเปิด
- **Strata แจ้ง `native dense: duplicate tensor blk.0.ffn_down_shexp.weight`:** ต้องส่ง `--native-dense-gguf` ชี้ไปที่ `qwen4-iq4xs-trunk40.gguf` คู่กับ `--native` ด้วยเสมอ (ห้ามปล่อยให้มันไปอ่านซ้ำจาก `--ple-gguf`)
- **Strata ปฏิเสธ `expert-profile.bin` ที่แถมมา:** ไฟล์ที่แถมมาเป็นขนาด `48×512` (Flash-Next) — ต้องใช้ `scripts/make_qwen4_profile.py` สร้าง `40×256` สำหรับ Qwen4
- **`--native-head-gguf` แจ้ง `missing general.architecture`:** หัวไฟล์ต้องมี metadata `qwen4exp.*` ครบถ้วน (`wisp/build_wisp_head.py` คัดลอก non-tokenizer KVs ครบ 61 ตัวอัตโนมัติแล้ว)
- **DeepSeek Harness แจ้ง `model ... does not declare image input`:** เพิ่ม `input: [text, image]` ใต้โมเดลใน `cordis.patch.yml` (ตาม `configs/dsh-provider.example.yml`) แล้วเปิด Session ใหม่
- **`llama.cpp` วิ่งบน CPU เฉยๆ (13–15 tok/s):** ไฟล์ zip ของ Unsloth CUDA 13 ไม่มี `cublas64_13.dll` และ `cublasLt64_13.dll` ต้องแตกจาก wheel `nvidia-cublas` 13.10 มาวางข้าง `llama-server.exe`
- **ความเร็วตกลง 30–40% หลังรีบูต:** เช็ก RAM ว่างก่อนเปิดโมเดล (`Get-CimInstance Win32_OperatingSystem`) โปรแกรม/service ที่เปิดเองตอนบูตอาจแย่ง RAM ไป ~2 GB ตั้ง service ที่ไม่ใช้ (เช่น SQL Server Express) เป็น Manual และปิดแอปหนัก ๆ ก่อน
- **รันงานหนักอื่นใน WSL2 (เช่น Ghidra / Docker):** อย่าลืมเพิ่ม `memory=` ใน `.wslconfig` ชั่วคราวก่อนรัน เพราะไฟล์ตัวอย่างล็อกไว้ที่ `1GB`

---

## Credits
- **Strata Inference Engine (`0.1.76` + Qwen4 CUDA DFlash2):** [Niko1221/Strata](https://github.com/Niko1221/Strata)
- **Qwen4-35B-A3B DFlash2 Draft Model:** [RadixArk/Qwen4-35B-A3B-Dflash2](https://huggingface.co/RadixArk/Qwen4-35B-A3B-Dflash2)
- **Wisp v3.3 Thai Anti-Hanzi-Leak Method & Calibration Activations:** [centillex/Qwen4-35B-A3B-TH-GGUF](https://huggingface.co/centillex/Qwen4-35B-A3B-TH-GGUF)
- **Qwen4-35B-A3B Uncensored GGUF (`IQ4_XS`):** [bartowski/OpenUncensored_Qwen4-35B-A3B-Uncensored-GGUF](https://huggingface.co/bartowski/OpenUncensored_Qwen4-35B-A3B-Uncensored-GGUF) / [OpenUncensored](https://huggingface.co/OpenUncensored)
- **SearXNG:** [searxng/searxng](https://github.com/searxng/searxng)

## License
The scripts and configs in this repository are under the [MIT License](LICENSE). Models, engines and third-party projects listed above keep their own licenses.
The model is uncensored: you are responsible for how you use it.
