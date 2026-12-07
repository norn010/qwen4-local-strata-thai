<a id="english"></a>
# Qwen4-35B-A3B Uncensored (IQ4_XS) on 8 GB VRAM + 32 GB RAM — Strata + Wisp Thai + CPU Vision + SearXNG

> 🌐 **Language:** **English** | [ภาษาไทย (Thai Version)](#thai)

Run **Qwen4-35B-A3B Uncensored (full 4-bit `IQ4_XS`)** with **128K context + Wisp v3.3 Thai anti-Hanzi-leak patch + CPU Vision (0 MB VRAM) + free local SearXNG Web Search** on a consumer desktop (**RTX 4060 Ti 8 GB + 32 GB RAM + NVMe SSD**) at **39–44.6 tok/s** and **1,397 tok/s 14k prefill (10.2 s — 5.6× faster than `llama.cpp`)** for **$0**.

> Tested end-to-end in **DeepSeek Harness with the Superpowers agent workflow** (building a full React + Vite + PokeAPI web app via strict TDD in one session: **6 turns · 104 steps · 5.1M tokens · 46% context (~60k tok) · 96% cache hit**) — sustained **`40 tok/s`**, avg TTFT **`4.4 s`**, GPU **`7.4/8.0 GB VRAM (67 °C)`**, NVMe disk **`1–3%`**, and WSL2 SearXNG down to **`~500 MB RAM`**. Every other local model we tested broke mid-workflow under Superpowers, whereas this stack finished all 104 steps with barely any speed drop from the raw terminal benchmark.

---

<a id="proof"></a>
## Real-World Proof (Superpowers Agent vs Raw Terminal Benchmark)

### 1) DeepSeek Harness + Superpowers Workflow (104 Steps Completed, Tool Calls + Vision + Browser)

- **End-to-end result:** Completed the full **Superpowers** workflow (planning → RED/GREEN TDD tests → implementation → screenshot verification `desktop-light.png` / `modal.png` → starting dev server & opening `http://localhost:5173`) across **6 turns · 104 steps (`29m4s` LLM time · `4m4s` tool time · `5.1M` tokens · `96%` cache hit · `46%` context)** with zero workflow derailment and zero unintended Chinese characters.
- **Speed vs Raw Terminal Benchmark (below):**
  - Raw CLI benchmark (*no large system prompt, no Superpowers skill injection, no tool calling*): **`44.6 tok/s` (Code)** / **`41.6 tok/s` (Prose)**.
  - Real-world 104-step Superpowers agent with tool calls & ~60k context: sustained **`40 tok/s`** (**only ~1.6–4.6 tok/s drop from raw CLI**) with **`4.4 s`** avg TTFT.
  - *Note: Other local models tested with Superpowers failed mid-run; this setup is the only local stack that completed all 104 steps cleanly.*

| Finished Run: Superpowers 104 steps (`40 tok/s`, TTFT `4.4s`, `5.1M tok`, `96%` cache) | Mid-Session: 47 steps (`39 tok/s`, TTFT `6.8s`, `2.1M tok`) |
|---|---|
| ![DSH Superpowers 104 steps](assets/dsh-superpowers-104steps.png) | ![DSH Session Stats](assets/dsh-session-stats.png) |

| Task Manager: 63 steps @ `40 tok/s` + `VmmemWSL` `500 MB` | RTX 4060 Ti 8 GB (100% Util, `7.4/8.0 GB`, NVMe `3%`) |
|---|---|
| ![Task Manager Processes](assets/task-manager-processes.jpg) | ![Task Manager GPU](assets/task-manager-gpu.png) |

**Prompt → Live Web App Output (`Pokémon Explorer` — React + Vite + PokeAPI):** Independently verified in a live browser across all **10/10 requirements** (20-card grid with official-artwork PNGs, instant search filter, 20-type dropdown from `/api/v2/type`, `Load More` +20, detail modal with 6 stats + hidden abilities, dark/light toggle, card hover lift, mobile responsive with 0 overflow, 0 console errors, 0 Chinese character leaks).

| Thai Prompt (10 Requirements + Superpowers) | Live Rendered Web App (10/10 QA Pass, 0 Console Errors) |
|---|---|
| ![Pokemon Explorer Prompt](assets/pokemon-explorer-prompt.png) | ![Pokemon Explorer Web Output](assets/pokemon-explorer-output.png) |

### 2) Raw Terminal Benchmark (CLI Only — No Tool Calling / No Superpowers)

> Direct CLI benchmark (`strata.exe` / `llama-server`) on short `Code`, `Prose`, and `14k Needle` prompts **without tool calling or agent harness overhead**, measuring peak raw engine throughput on RTX 4060 Ti 8 GB + 32 GB RAM.

![Raw Terminal Benchmark](assets/terminal-raw-benchmark.jpg)

---

## Benchmarks: Every Method We Tested

> Local PC testbed: **Intel i5-13500 · 32 GB DDR5-4000 (4×8 GB) · RTX 4060 Ti 8 GB · NVMe SSD · Windows 11**

### 1) Local PC ($0 / Free)

| Method / Engine | Quantization | Code (t/s) | Prose (t/s) | 14k Prefill | Summary / Verdict |
|---|---|---:|---:|---:|---|
| **🏆 Strata GGUF (`--prefill 2048`)**<br>*Main stack: Wisp Thai + CPU Vision* | Full 4-bit `IQ4_XS`<br>+ Wisp `Q8_0` 540 MB | **44.6**<br>*(104-step: **40**)* | **41.6** | **1,397 t/s**<br>*(10.2 s)* | **Best overall** · 128K · 0-VRAM Vision · Tool 6/6 · 0/8 Hanzi leaks · Superpowers 104 steps passed |
| Strata GGUF (`--prefill 1024`) | Full 4-bit `IQ4_XS` | 44.6 | 41.6 | 981 t/s<br>*(14.5 s)* | Alternative if prioritizing 14k decode (**43.2 t/s** vs 32.8 t/s) |
| Strata GGUF + MTP `Q8_0` | 4-bit + 2.0 GB MTP | 26.9–31.4 | — | — | ❌ Worse on 8 GB VRAM (MTP uses ~2.1 GB VRAM, shrinking expert cache to 280 slots) |
| Strata GGUF + DFlash2 `Q4_0` | 4-bit + 212 MiB pack | *(pending upstream)* | — | — | ⏳ Pre-packed and ready; awaiting Qwen4 shape support in Strata |
| Strata `SC117 Compact` (`--spec 1`) | 2.13 bpw (11.5 GB) | **51.0** | 29.5–29.8 | 542–715 t/s<br>*(19.9–26.3 s)* | Fast, but lower fidelity (~89.3% BF16 match) and no direct Wisp head support |
| Strata `SC117 Balanced` | 4.85 bpw (22.6 GB) | 13.8 | — | — | ❌ Fails RAM pinning on 32 GB RAM (spills 17.7 GiB / 512 tok to SSD) |
| Strata `SC117 Ultra` | 6.21 bpw (28.1 GB) | 8.95 | — | — | ❌ Unusable on 32 GB RAM (spills 59.9 GiB / 512 tok to SSD) |
| `llama.cpp` tuned (`-t 6 -tb 14`, MTP Q4) | 4-bit `IQ4_XS` + 1.27 GB | 34.5<br>*(warm 42–46)* | 29.6<br>*(warm 37–39)* | 249 t/s<br>*(57.5 s)* | Fallback (`serve_llamacpp.ps1`) · Prefill is **5.6× slower** than Strata |
| `llama.cpp` default (`-t 14`, MTP Q8) | 4-bit `IQ4_XS` + 2.02 GB | 29.3 | 26.1 | 246 t/s<br>*(58.1 s)* | 13–18% slower than tuned `-t 6 -tb 14` + requantized MTP `Q4_K_M` |

- **Decode at 14k context:** `llama.cpp` ~23–25 t/s · `SC117 Compact` 29–35 t/s · `Strata IQ4_XS (--prefill 2048)` **32.8 t/s** · `Strata IQ4_XS (--prefill 1024)` **43.2 t/s**.
- **Measured hardware ceilings:** On Windows 8 GB VRAM, `llama.cpp` `-ub >= 1024` or `--n-cpu-moe <= 36` triggers WDDM VRAM spill and halves throughput. For DFlash2, `Strata v0.2.28` and `main` (`engine/src/core/dflash2.cpp:232`) currently hardcode Flash-Next geometry (`N=2560, NH=32, NKV=8`) rather than Qwen4 (`N=2048, NH=16, NKV=2`).

### 2) Comparison vs Google Colab (When Paid Credits Are Worth It)

| Colab GPU / Stack | Quant / Engine | Code (t/s) | Prose (t/s) | Prefill | Notes |
|---|---|---:|---:|---:|---|
| **L4 (24 GB)** — `llama.cpp` + MTP Q4 (`-Ncm 6`) | `IQ4_XS` + Vision + 128K | 50.2 | 40.0 | ~2,200 t/s | ~2.3 units/hr — **free local Strata nearly matches L4, eliminating L4 spend** |
| **A100 (40 GB)** — `Strata v0.2.28` (`cuda12`) | `Balanced` Plain / MTP `K=2` | 118.6 / 167.2 | 110.0 / 128.7 | High | ~8 s load; requires `cuda12` build (`cuda13` build lacks `sm_80`) |
| **A100 (40 GB)** — `vLLM W4A16 + DFlash2` *(RAM)* | W4A16 Uncensored + DFlash2 | **358**<br>*(4-stream: 965)* | **158** | **~7,000 t/s**<br>*(123k in 17 s)* | **Fastest** — worth Colab credits only for 350+ t/s or multi-stream batching |

---

## Why This Stack Works on 8 GB VRAM + 32 GB RAM

1. **`--ple-io direct` (frees 10.7 GiB of RAM):** Qwen4-35B-A3B includes a **10.7 GiB** Per-Layer Embedding (Engram) table. Reading it directly from NVMe takes only **0.9–11 ms** per step without locking system RAM, leaving enough of 32 GB RAM to hold all **15.94 GiB** of 4-bit `IQ4_XS` MoE experts with zero SSD thrashing.
2. **Maximized VRAM Expert Cache (`--kv q4_0 --kv-grow --expert-cache 1920 --expert-cache-per-layer`):** Quantized growing KV cache leaves enough VRAM on the RTX 4060 Ti 8 GB for **1,920 hot expert slots** (72–94% hit rate in real coding sessions) with ~400–500 MiB headroom to avoid WDDM spills.
3. **`--prefill 2048`:** Accelerates 14k prefill from `249 tok/s` (`llama.cpp`, 57.5 s) to **`1,397 tok/s` (10.2 s)** and keeps 104-step agent average TTFT at **`4.4 s`**.
4. **Zero-VRAM CPU Vision (`gpu: false, threads: 12`):** Runs `strata-vision.exe` + `mmproj-BF16` entirely on CPU — steals **0 MB VRAM** from the expert cache and reads Thai UI screenshots in ~12.4 s.
5. **Pure-Python Wisp v3.3 Thai Patch (`wisp/build_wisp_head.py`):**
   - Exact Python/NumPy port of `centillex/Qwen4-35B-A3B-TH-GGUF` (`qwen4_thai_fix.wisp` v3.3: Rank-3 Ridge `lambda=16000` + Thai/Hanzi/foreign token mask).
   - Writes a standalone **540 MB** `Q8_0` `output.weight` GGUF preserving all 61 non-tokenizer `qwen4exp.*` metadata KVs for `--native-head-gguf` — no Rust compiler, no `gguf-py` dependency, and no 32 GB full-model rewrite.
   - Verified: **0/8 unintended Hanzi leaks** on Thai prompts, intentional Chinese translation preserved (`สวัสดี (你好) ขอบคุณ (谢谢)`), **6/6 tool calls**.
6. **Local SearXNG + WSL2 Tuning (1.68 GB → 500 MB RAM):**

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
│   ├── dsh-superpowers-104steps.png   # Finished 104-step Superpowers run (40 tok/s, TTFT 4.4s, 5.1M tok, 96% cache)
│   ├── dsh-session-stats.png          # Mid-session stats (47 steps, 39 tok/s, TTFT 6.8s)
│   ├── pokemon-explorer-prompt.png    # 10-point Thai prompt used to generate Pokémon Explorer
│   ├── pokemon-explorer-output.png    # Live rendered web app (React + Vite + PokeAPI, 10/10 QA pass)
│   ├── task-manager-processes.jpg     # 63 steps @ 40 tok/s + strata 17.6 GB + VmmemWSL 500 MB
│   ├── task-manager-gpu.png           # RTX 4060 Ti 100%, 7.4/8.0 GB VRAM, NVMe 3%
│   └── terminal-raw-benchmark.jpg     # Raw CLI benchmark table (no tool calls)
├── configs/
│   ├── strata_iq4xs.example.json      # Strata config (Wisp Thai + CPU Vision + 128K + PLE direct)
│   ├── dsh-provider.example.yml       # DeepSeek Harness provider + local SearXNG plugin snippet
│   ├── wslconfig.example              # C:\Users\<user>\.wslconfig (1GB cap + no WSLg + autoMemoryReclaim)
│   └── wsl.conf.example               # /etc/wsl.conf (systemd=false)
├── scripts/
│   ├── serve_strata.ps1               # Main launcher (Strata + auto-start SearXNG; supports -NoSearch)
│   ├── serve_llamacpp.ps1             # Tuned Unsloth llama.cpp fallback launcher
│   ├── make_qwen4_profile.py          # Generates initial 40x256 STRP v1 expert profile for Strata
│   └── verify_wisp_vision.py          # Audits 8 Thai prompts, bilingual control, Vision, and 6/6 tool calls
├── wisp/
│   └── build_wisp_head.py             # Pure Python/NumPy builder for wisp_thai_head_q8_0.gguf
└── searxng/
    ├── adapter.py                     # DeepSeek Search API (/v1/tools/search) -> Local SearXNG + image intent
    ├── start.ps1                      # Launches SearXNG (:8888) + Adapter (:8181) in WSL2
    ├── stop.ps1                       # Stops SearXNG + runs `wsl --shutdown` to reclaim RAM immediately
    └── stop.sh                        # Kills searx.webapp + adapter.py inside WSL
```

---

## Step-by-Step Setup (Windows + CUDA 13)

> Examples below use `D:\AI\qwen4unc` (adjust to any NVMe SSD path).

### Step 1: Prepare Strata Engine & Model
1. Download **Strata v0.2.28** (`strata-q4-lite-...-windows-x86_64-cuda-cuda13.tar.gz` and `strata-control-...-windows-x86_64.zip` from [Niko1221/Strata](https://github.com/Niko1221/Strata)) and extract to `D:\AI\qwen4unc\strata\`.
2. Download model files into `D:\AI\qwen4unc\models\`:
   - `OpenUncensored_Qwen4-35B-A3B-Uncensored-IQ4_XS.gguf` (~30 GB, from `bartowski/OpenUncensored_Qwen4-35B-A3B-Uncensored-GGUF`)
   - `mmproj-Qwen4-35B-A3B-Uncensored-BF16.gguf` (~861 MB, for Vision)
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

### Step 2: Build the Wisp v3.3 Thai Head (`wisp_thai_head_q8_0.gguf`)
1. Download `qwen4_thai_activations.gguf` (~9 MB) from [centillex/Qwen4-35B-A3B-TH-GGUF](https://huggingface.co/centillex/Qwen4-35B-A3B-TH-GGUF) into `D:\AI\qwen4unc\wisp\`.
2. Build the 540 MB patched `output.weight` GGUF (~15–30 s, requires only Python + NumPy):
   ```powershell
   & $PY wisp\build_wisp_head.py `
       --activations D:\AI\qwen4unc\wisp\qwen4_thai_activations.gguf `
       --src         D:\AI\qwen4unc\strata_iq4xs\qwen4-iq4xs-trunk40.gguf `
       --out         D:\AI\qwen4unc\strata_iq4xs\wisp_thai_head_q8_0.gguf
   ```

### Step 3: Configure & Launch the Server
1. Copy `configs/strata_iq4xs.example.json` to `D:\AI\qwen4unc\strata_iq4xs.json` (update paths if placed elsewhere).
2. Start the OpenAI/Anthropic-compatible API (`http://127.0.0.1:8098/v1`):
   ```powershell
   # Full stack (Strata + Wisp Thai + CPU Vision + auto-starts local SearXNG if installed)
   powershell -File scripts\serve_strata.ps1

   # Without web search (skips SearXNG and runs `wsl --shutdown` to reclaim RAM if already running)
   powershell -File scripts\serve_strata.ps1 -NoSearch
   ```
3. Run the verification suite (8 Thai prompts + bilingual Chinese control + Vision + 6/6 tool calls):
   ```powershell
   & $PY scripts\verify_wisp_vision.py --image path\to\screenshot.png
   ```

### Step 4 (Optional): Local SearXNG + 500 MB WSL2 Tuning
1. Install SearXNG inside WSL Ubuntu (`/opt/searxng`, `/opt/searxng-venv`, enable `formats: [html, json]` in `/etc/searxng/settings.yml`).
2. Copy `searxng/` to `D:\AI\searxng\`, create a random secret in `D:\AI\searxng\token.txt` (never commit it!), and set User environment variable `SEARXNG_ADAPTER_KEY` to the same secret.
3. Copy `configs/wslconfig.example` → `C:\Users\<YourUser>\.wslconfig` and `configs/wsl.conf.example` → `/etc/wsl.conf` in Ubuntu, then run `wsl --shutdown`.
4. Add `qwen4local` (`input: [text, image]`) and `web-deepseek-api` (`http://127.0.0.1:8181`) using `configs/dsh-provider.example.yml`.
5. Stop everything cleanly to reclaim 100% RAM & VRAM (e.g., before gaming):
   ```powershell
   Get-Process strata, strata-vision -ErrorAction SilentlyContinue | Stop-Process -Force
   powershell -File searxng\stop.ps1
   ```

### Known Pitfalls & Fixes
- **`native dense: duplicate tensor blk.0.ffn_down_shexp.weight`:** Always pass `--native-dense-gguf` pointing to `qwen4-iq4xs-trunk40.gguf` alongside `--native`.
- **Bundled `expert-profile.bin` rejected:** The default file is `48×512` (Flash-Next); use `scripts/make_qwen4_profile.py` to generate `40×256` for Qwen4.
- **`--native-head-gguf` reports `missing general.architecture`:** The head GGUF must retain `qwen4exp.*` metadata KVs (`wisp/build_wisp_head.py` copies all 61 non-tokenizer KVs verbatim).
- **DeepSeek Harness says `model ... does not declare image input`:** Add `input: [text, image]` under your model in `cordis.patch.yml` (see `configs/dsh-provider.example.yml`) and start a new session.
- **Unsloth `llama.cpp` CUDA 13 silently runs on CPU (13–15 tok/s):** The zip omits `cublas64_13.dll` and `cublasLt64_13.dll`; extract them from the `nvidia-cublas` 13.10 wheel beside `llama-server.exe`.
- **Running heavy workloads in WSL2 (e.g., Ghidra / Docker):** Temporarily raise `memory=` in `.wslconfig`, since `wslconfig.example` caps WSL2 at `1GB`.

---

<a id="thai"></a>
# 🇹🇭 เวอร์ชันภาษาไทย (Thai Version)

> ⬆️ [กลับไปด้านบน (English Version)](#english) · [ดูภาพหลักฐานทั้งหมด (Screenshots)](#proof)

รัน **Qwen4-35B-A3B Uncensored (4-bit `IQ4_XS` เต็ม)** แบบ **128K Context + แก้หลุดภาษาจีน (Wisp v3.3 ไทย) + อ่านรูป (CPU Vision กิน VRAM 0 MB) + ค้นเว็บฟรี (SearXNG)** บนคอมบ้านสเปก **RTX 4060 Ti 8 GB + RAM 32 GB + NVMe SSD** ได้ที่ **39–44.6 tok/s** และ **14k Prefill 1,397 tok/s (10.2 วินาที — เร็วกว่า `llama.cpp` 5.6×)** โดยเสียค่าใช้จ่าย **0 บาท**

> ทดสอบจริงใน **DeepSeek Harness + สกิล Superpowers เต็มรูปแบบ** (TDD สร้างเว็บแอป `Pokémon Explorer` ครบจบในเซสชันเดียว: **6 turns · 104 steps · 5.1M tokens · Context 46% / ~60k tok · Cache hit 96%**) วิ่งนิ่งที่ **`40 tok/s`**, Avg TTFT **`4.4s`**, VRAM **`7.4/8.0 GB (67 °C)`**, SSD แทบไม่ทำงาน (**`1–3%`**), และ WSL2 SearXNG กินแรมเพียง **`~500 MB`** — โมเดล Local ตัวอื่นที่เคยลองกับสกิล Superpowers พังกลางทางทุกตัว แต่สูตรนี้รันจบครบ 104 steps ตรวจ QA หน้าเว็บจริงผ่าน **10/10 ข้อ** และความเร็วตกจากตอนเทสต์ Terminal เปล่า (*ไม่มี Tool Call / ไม่มี Superpowers*: `44.6` Code / `41.6` Prose) แค่ **~1.6–4.6 tok/s** เท่านั้น

---

## ตารางเปรียบเทียบทุกวิธีที่ทดลองจริง

> เครื่องทดสอบฝั่ง Local PC: **Intel i5-13500 · RAM 32 GB DDR5-4000 (4×8 GB) · RTX 4060 Ti 8 GB · NVMe SSD · Windows 11**

### 1) Local PC (ฟรี 100%)

| วิธี / Engine | ความละเอียด | Code (t/s) | Prose (t/s) | Prefill 14k | สรุป / หมายเหตุ |
|---|---|---:|---:|---:|---|
| **🏆 Strata GGUF (`--prefill 2048`)**<br>*วิธีหลัก: Wisp ไทย + CPU Vision* | 4-bit `IQ4_XS` เต็ม<br>+ Wisp `Q8_0` 540 MB | **44.6**<br>*(งานจริง **40**)* | **41.6** | **1,397 t/s**<br>*(10.2 s)* | **ดีที่สุดโดยรวม** · 128K · Vision 0 VRAM · Tool 6/6 · หลุดจีน 0/8 · Superpowers 104 steps ผ่าน |
| Strata GGUF (`--prefill 1024`) | 4-bit `IQ4_XS` เต็ม | 44.6 | 41.6 | 981 t/s<br>*(14.5 s)* | ทางเลือกเน้น Decode ที่ 14k เร็วสุด (**43.2 t/s** เทียบ 32.8 t/s) |
| Strata GGUF + MTP `Q8_0` | 4-bit + MTP 2.0 GB | 26.9–31.4 | — | — | ❌ ไม่คุ้มบน 8 GB (MTP กิน VRAM ~2.1 GB แคชหดเหลือ 280 slots) |
| Strata GGUF + DFlash2 `Q4_0` | 4-bit + 212 MiB | *(รออัปเดต)* | — | — | ⏳ แพ็กเตรียมรอไว้ (Strata ยังไม่รองรับ shape ของ Qwen4) |
| Strata `SC117 Compact` (`--spec 1`) | 2.13 bpw (11.5 GB) | **51.0** | 29.5–29.8 | 542–715 t/s<br>*(19.9–26.3 s)* | เร็วแต่ความคมต่ำกว่า (~89.3% BF16), ไม่รองรับ Wisp ไทย |
| Strata `SC117 Balanced` | 4.85 bpw (22.6 GB) | 13.8 | — | — | ❌ แรม 32 GB ล็อกไม่พอ (spill SSD 17.7 GiB / 512 tok) |
| Strata `SC117 Ultra` | 6.21 bpw (28.1 GB) | 8.95 | — | — | ❌ ใช้จริงไม่ได้บน 32 GB (spill SSD 59.9 GiB / 512 tok) |
| `llama.cpp` จูนแล้ว (`-t 6 -tb 14`, MTP Q4) | 4-bit `IQ4_XS` + 1.27 GB | 34.5<br>*(warm 42–46)* | 29.6<br>*(warm 37–39)* | 249 t/s<br>*(57.5 s)* | Fallback (`serve_llamacpp.ps1`) · Prefill ช้ากว่า Strata **5.6×** |
| `llama.cpp` เดิม (`-t 14`, MTP Q8) | 4-bit `IQ4_XS` + 2.02 GB | 29.3 | 26.1 | 246 t/s<br>*(58.1 s)* | ช้ากว่าหลังจูน `-t 6 -tb 14` + MTP `Q4_K_M` 13–18% |

- **Decode ที่บริบท 14k:** `llama.cpp` ~23–25 t/s · `SC117 Compact` 29–35 t/s · `Strata IQ4_XS (--prefill 2048)` **32.8 t/s** · `Strata IQ4_XS (--prefill 1024)` **43.2 t/s**
- **ข้อจำกัดที่พบ:** `llama.cpp` บน Windows 8 GB VRAM ถ้าตั้ง `-ub >= 1024` หรือ `--n-cpu-moe <= 36` จะเกิด WDDM spill ความเร็วตกครึ่ง · ส่วน `Strata v0.2.28` & `main` (`dflash2.cpp:232`) ยังฮาร์ดโค้ดรูปทรง Flash-Next (`N=2560, NH=32, NKV=8`) แทน Qwen4 (`N=2048, NH=16, NKV=2`)

### 2) เทียบกับ Google Colab (ตัดสินใจว่าเมื่อไหร่ควรใช้เครดิต)

| GPU / วิธีบน Colab | Quant / Engine | Code (t/s) | Prose (t/s) | Prefill | หมายเหตุ |
|---|---|---:|---:|---:|---|
| **L4 (24 GB)** — `llama.cpp` + MTP Q4 (`-Ncm 6`) | `IQ4_XS` + Vision + 128K | 50.2 | 40.0 | ~2,200 t/s | ~2.3 units/ชม. — **เครื่องบ้านฟรีไล่บี้จนแทบไม่ต้องเช่า L4** |
| **A100 (40 GB)** — `Strata v0.2.28` (`cuda12`) | `Balanced` Plain / MTP `K=2` | 118.6 / 167.2 | 110.0 / 128.7 | สูง | โหลด ~8 s (ต้องใช้ build `cuda12` เพราะ `cuda13` ไม่มี `sm_80`) |
| **A100 (40 GB)** — `vLLM W4A16 + DFlash2` *(RAM)* | W4A16 Uncensored + DFlash2 | **358**<br>*(4-stream: 965)* | **158** | **~7,000 t/s**<br>*(123k ใน 17 s)* | **เร็วสุด** — คุ้มจ่ายเฉพาะงานที่ต้องการ 350+ t/s หรือรันหลายแชทพร้อมกัน |

---

## ทำไมวิธีนี้ถึงแรงบน 8 GB VRAM + 32 GB RAM?

1. **`--ple-io direct` (ปลดล็อก RAM 10.7 GiB):** Qwen4-35B-A3B มีตาราง Per-Layer Embedding / Engram ขนาด **10.7 GiB** ปกติจะกิน RAM จนไม่พอเก็บ MoE Experts — Flag `--ple-io direct` ให้อ่าน PLE จาก NVMe โดยตรง (ใช้เวลาเพียง **0.9–11 ms** ต่อรอบ) ทำให้ RAM 32 GB เหลือพอเก็บ MoE Experts 4-bit (`IQ4_XS`) ทั้ง **15.94 GiB** โดยไม่เกิด SSD thrashing
2. **ดัน Expert Cache บน VRAM ให้สุด (`--kv q4_0 --kv-grow --expert-cache 1920 --expert-cache-per-layer`):** บีบ KV Cache เป็น `q4_0` แบบโตตามจริง ทำให้ยัด hot experts ลง RTX 4060 Ti 8 GB ได้ถึง **1,920 slots** (Hit rate ในงานจริง **72–94%**) โดยยังเหลือ VRAM ~400–500 MiB ไม่ล้น WDDM
3. **`--prefill 2048`:** ดันความเร็ว Prefill 14k tokens จาก `249 tok/s` (`llama.cpp` 57.5 s) → **`1,397 tok/s` (10.2 s)** และทำให้ Agent Superpowers ยาว 104 steps (5.1M tokens) มี Avg TTFT เพียง **4.4s** (Cache hit 96%)
4. **CPU Vision (`gpu: false, threads: 12`):** รัน `strata-vision.exe` + `mmproj-BF16` บน CPU — **กิน VRAM 0 MB** ไม่ไปแย่ง expert cache ของข้อความ และอ่านภาพสกรีนช็อตภาษาไทยจบใน **~12.4 วินาที**
5. **Wisp v3.3 ไทย (`wisp/build_wisp_head.py`) — แก้หลุดจีน 0/8 โดยไม่ต้องลง Rust:**
   - พอร์ตสูตร **Rank-3 Ridge (`lambda=16000`) + Thai/Hanzi/Foreign token mask** จาก `centillex/Qwen4-35B-A3B-TH-GGUF` เป็น Python/NumPy ล้วนๆ
   - แพตช์เฉพาะ `output.weight` (`Q8_0`, 540 MB) พร้อมคัดลอก `qwen4exp.*` metadata KVs ครบ 61 ตัว เพื่อ mount ผ่าน `--native-head-gguf` โดยไม่ต้องเขียนทับไฟล์ GGUF 32 GB
   - ผลตรวจ: **0/8 หลุดอักษรจีน** ในพรอมพ์ภาษาไทย 8 หมวด, ยังแปลภาษาจีนได้เมื่อสั่งตรงๆ (`สวัสดี (你好) ขอบคุณ (谢谢)`), และ Tool Calling ผ่าน **6/6**
6. **SearXNG + จูน WSL2 ลดแรมจาก 1.68 GB → 500 MB:**

| ขั้นตอนจูน WSL2 (สำหรับ SearXNG Web Search) | RAM `vmmemWSL` บน Windows | RAM `used` ใน Ubuntu | Windows Free RAM |
|---|---:|---:|---:|
| เดิม (ไม่จูน, `systemd=true`, WSLg เปิด) | 1,679 MB | 724 MB | 1.54 GB |
| ปิด `systemd=false` + `.wslconfig` `memory=1GB` + `autoMemoryReclaim=gradual` | 973 MB | 499 MB | 3.53 GB |
| **+ ปิด WSLg (`guiApplications=false`)** | **647 MB** *(หดเหลือ **500.3 MB** ตอน idle!)* | **316 MB** *(Swap 0 MB)* | **4.37 GB** |

---

## วิธีติดตั้งและใช้งานทีละขั้นตอน (Windows + CUDA 13)

> ตัวอย่างด้านล่างใช้โฟลเดอร์หลัก `D:\AI\qwen4unc` (ปรับเป็นพาร์ทิชัน NVMe ของคุณได้ทุกที่)

### ขั้นที่ 1: เตรียม Strata Engine & โมเดล
1. ดาวน์โหลด **Strata v0.2.28** (`strata-q4-lite-...-windows-x86_64-cuda-cuda13.tar.gz` และ `strata-control-...-windows-x86_64.zip` จาก `Niko1221/Strata`) แตกไว้ที่ `D:\AI\qwen4unc\strata\`
2. ดาวน์โหลดไฟล์โมเดลไว้ที่ `D:\AI\qwen4unc\models\`:
   - `OpenUncensored_Qwen4-35B-A3B-Uncensored-IQ4_XS.gguf` (~30 GB, จาก `bartowski/OpenUncensored_Qwen4-35B-A3B-Uncensored-GGUF`)
   - `mmproj-Qwen4-35B-A3B-Uncensored-BF16.gguf` (~861 MB, สำหรับ Vision)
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

### ขั้นที่ 2: สร้าง Wisp ไทย (`wisp_thai_head_q8_0.gguf`)
1. ดาวน์โหลด `qwen4_thai_activations.gguf` (~9 MB) จาก `centillex/Qwen4-35B-A3B-TH-GGUF` ไว้ที่ `D:\AI\qwen4unc\wisp\`
2. รันสคริปต์สร้างหัวโมเดลภาษาไทย (ใช้เวลา ~15–30 วินาที, ใช้แค่ Python + NumPy):
   ```powershell
   & $PY wisp\build_wisp_head.py `
       --activations D:\AI\qwen4unc\wisp\qwen4_thai_activations.gguf `
       --src         D:\AI\qwen4unc\strata_iq4xs\qwen4-iq4xs-trunk40.gguf `
       --out         D:\AI\qwen4unc\strata_iq4xs\wisp_thai_head_q8_0.gguf
   ```

### ขั้นที่ 3: ตั้งค่า Config & สตาร์ทเซิร์ฟเวอร์
1. คัดลอก `configs/strata_iq4xs.example.json` ไปที่ `D:\AI\qwen4unc\strata_iq4xs.json` (แก้ path หากวางไว้ไดรฟ์อื่น)
2. สตาร์ทเซิร์ฟเวอร์ (`http://127.0.0.1:8098/v1`):
   ```powershell
   # รันครบชุด (Strata + Wisp ไทย + Vision + เปิด SearXNG ให้อัตโนมัติ)
   powershell -File scripts\serve_strata.ps1

   # รันแบบไม่ใช้เว็บเสิร์ช (ข้าม SearXNG และสั่ง wsl --shutdown คืนแรมทันทีถ้าเปิดค้างอยู่)
   powershell -File scripts\serve_strata.ps1 -NoSearch
   ```
3. ทดสอบคุณภาพทั้งหมด (Hanzi leak 0/8 + Bilingual + Vision + Tool calls 6/6):
   ```powershell
   & $PY scripts\verify_wisp_vision.py --image path\to\screenshot.png
   ```

### ขั้นที่ 4 (ตัวเลือกเสริม): ตั้งค่า Local SearXNG + จูน WSL2 เหลือ ~500 MB
1. ติดตั้ง SearXNG ใน WSL Ubuntu (`/opt/searxng`, `/opt/searxng-venv`, เปิด `formats: [html, json]` ใน `/etc/searxng/settings.yml`)
2. คัดลอกโฟลเดอร์ `searxng/` ไปไว้ที่ `D:\AI\searxng\` และสร้างรหัสลับสุ่มใน `D:\AI\searxng\token.txt` (ห้าม commit!) แล้วตั้ง User Environment Variable ชื่อ `SEARXNG_ADAPTER_KEY` ให้ตรงกัน
3. นำ `configs/wslconfig.example` ไปวางที่ `C:\Users\<YourUser>\.wslconfig` และ `configs/wsl.conf.example` ไปวางที่ `/etc/wsl.conf` ใน Ubuntu แล้วรัน `wsl --shutdown`
4. เพิ่ม provider `qwen4local` (`input: [text, image]`) และ `web-deepseek-api` (`http://127.0.0.1:8181`) ตามตัวอย่างใน `configs/dsh-provider.example.yml`
5. เมื่อต้องการปิดทั้งหมดเพื่อเล่นเกม / คืน RAM & VRAM 100%:
   ```powershell
   Get-Process strata, strata-vision -ErrorAction SilentlyContinue | Stop-Process -Force
   powershell -File searxng\stop.ps1
   ```

### ปัญหาที่พบบ่อย & วิธีแก้ (Known Pitfalls)
- **Strata แจ้ง `native dense: duplicate tensor blk.0.ffn_down_shexp.weight`:** ต้องส่ง `--native-dense-gguf` ชี้ไปที่ `qwen4-iq4xs-trunk40.gguf` คู่กับ `--native` ด้วยเสมอ (ห้ามปล่อยให้มันไปอ่านซ้ำจาก `--ple-gguf`)
- **Strata ปฏิเสธ `expert-profile.bin` ที่แถมมา:** ไฟล์ที่แถมมาเป็นขนาด `48×512` (Flash-Next) — ต้องใช้ `scripts/make_qwen4_profile.py` สร้าง `40×256` สำหรับ Qwen4
- **`--native-head-gguf` แจ้ง `missing general.architecture`:** หัวไฟล์ต้องมี metadata `qwen4exp.*` ครบถ้วน (`wisp/build_wisp_head.py` คัดลอก non-tokenizer KVs ครบ 61 ตัวอัตโนมัติแล้ว)
- **DeepSeek Harness แจ้ง `model ... does not declare image input`:** เพิ่ม `input: [text, image]` ใต้โมเดลใน `cordis.patch.yml` (ตาม `configs/dsh-provider.example.yml`) แล้วเปิด Session ใหม่
- **`llama.cpp` วิ่งบน CPU เฉยๆ (13–15 tok/s):** ไฟล์ zip ของ Unsloth CUDA 13 ไม่มี `cublas64_13.dll` และ `cublasLt64_13.dll` ต้องแตกจาก wheel `nvidia-cublas` 13.10 มาวางข้าง `llama-server.exe`
- **รันงานหนักอื่นใน WSL2 (เช่น Ghidra / Docker):** อย่าลืมเพิ่ม `memory=` ใน `.wslconfig` ชั่วคราวก่อนรัน เพราะไฟล์ตัวอย่างล็อกไว้ที่ `1GB`

---

## Credits
- **Strata Inference Engine:** [Niko1221/Strata](https://github.com/Niko1221/Strata)
- **Wisp v3.3 Thai Anti-Hanzi-Leak Method & Calibration Activations:** [centillex/Qwen4-35B-A3B-TH-GGUF](https://huggingface.co/centillex/Qwen4-35B-A3B-TH-GGUF)
- **Qwen4-35B-A3B Uncensored GGUF (`IQ4_XS`):** [bartowski/OpenUncensored_Qwen4-35B-A3B-Uncensored-GGUF](https://huggingface.co/bartowski/OpenUncensored_Qwen4-35B-A3B-Uncensored-GGUF) / [OpenUncensored](https://huggingface.co/OpenUncensored)
- **SearXNG:** [searxng/searxng](https://github.com/searxng/searxng)
