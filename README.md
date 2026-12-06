# Qwen4-35B-A3B Uncensored (IQ4_XS) on 8 GB VRAM + 32 GB RAM — Strata + Wisp ไทย + CPU Vision + SearXNG

รัน **Qwen4-35B-A3B Uncensored (4-bit `IQ4_XS` เต็ม)** แบบ **128K Context + แก้หลุดภาษาจีน (Wisp v3.3 ไทย) + อ่านรูป (CPU Vision) + ค้นเว็บฟรี (SearXNG)** บนคอมบ้านสเปก **RTX 4060 Ti 8 GB + RAM 32 GB + NVMe SSD** ได้ที่ **39–44.6 tok/s** และ **14k Prefill 1,397 tok/s (10.2 วินาที — เร็วกว่า `llama.cpp` 5.6×)** โดยเสียค่าใช้จ่าย **0 บาท**

> ทดสอบจริงใน **DeepSeek Harness + สกิล Superpowers เต็มรูปแบบ** (TDD สร้างเว็บแอปครบจบในเซสชันเดียว: **6 turns · 104 steps · 5.1M tokens · Context 46% / ~60k tok · Cache hit 96%**) วิ่งนิ่งที่ **40 tok/s**, Avg TTFT **4.4s**, VRAM **7.4/8.0 GB (67 °C)**, SSD แทบไม่ทำงาน (**1–3%**), และ WSL2 SearXNG กินแรมเพียง **~500 MB** — โมเดล Local ตัวอื่นที่เคยลองกับสกิล Superpowers มักพังกลางทาง แต่สูตรนี้รันจบครบ 104 steps และความเร็วตกจากตอนเทสต์ Terminal เปล่า (ไม่มี tool call) แค่นิดเดียว!

---

## ผลใช้งานจริง (Real-World Superpowers Agent vs Raw Terminal Benchmark)

### 1) งานจริงใน DeepSeek Harness + สกิล Superpowers (104 steps จบครบ + Tool Calls + Vision + Browser)

- **ผลลัพธ์:** รัน workflow **Superpowers** (วางแผน → เขียน test แบบ TDD RED/GREEN → แก้โค้ด → แคปหน้าจอตรวจ `desktop-light.png` / `modal.png` → สตาร์ท dev server และเปิด `http://localhost:5173`) จนจบครบ **6 turns · 104 steps (LLM time 29m4s · Tool time 4m4s · 5.1M tokens · Cache hit 96% · Context 46%)** โดยไม่หลุดโฟลว์และไม่หลุดอักษรจีน
- **ความเร็วเมื่อเทียบกับ Terminal เปล่า (รูปด้านล่าง):**
  - เทสต์ Terminal เปล่า (*ไม่มี system prompt ใหญ่, ไม่มี Superpowers skill injection, ไม่มี tool call*): **44.6 tok/s (Code)** / **41.6 tok/s (Prose)**
  - รันจริงแบบมี Superpowers + Tool Calls 104 steps + Context ยาว 46% (~60k tok): ยังได้เฉลี่ย **`40 tok/s`** (**ลดลงจากเทสต์ Terminal เปล่าแค่ ~1.6–4.6 tok/s** และ Avg TTFT เหลือเพียง **`4.4s`**!)
  - *(หมายเหตุ: โมเดล Local ตัวอื่นที่เคยลองรันคู่กับสกิล Superpowers พังทุกตัวกลางทาง มีตัวนี้ที่ลากจนจบ 104 steps ใช้งานจริงได้)*

| จบงานจริง: Superpowers 104 steps (`40 tok/s`, TTFT `4.4s`, `5.1M tok`, Cache `96%`) | กลางเซสชัน: 47 steps (`39 tok/s`, TTFT `6.8s`, `2.1M tok`) |
|---|---|
| ![DSH Superpowers 104 steps](assets/dsh-superpowers-104steps.png) | ![DSH Session Stats](assets/dsh-session-stats.png) |

| Task Manager: 63 steps @ `40 tok/s` + `VmmemWSL` 500 MB | GPU RTX 4060 Ti 8 GB (100% Util, `7.4/8.0 GB`, NVMe 3%) |
|---|---|
| ![Task Manager Processes](assets/task-manager-processes.jpg) | ![Task Manager GPU](assets/task-manager-gpu.png) |

**ตัวอย่าง Prompt → หน้าเว็บจริงที่โมเดลสร้างจนจบในเซสชัน 104 steps (`Pokémon Explorer` — React + Vite + PokeAPI):** ตรวจ QA บนเบราว์เซอร์จริงผ่านครบ **10/10 ข้อ** (Grid 20 การ์ด + official-artwork, ค้นหาสด, กรอง 20 ประเภทจาก `/api/v2/type`, Load More +20, Modal รายละเอียด + 6 Stats, Dark/Light mode, Hover lift, Responsive มือถือ 0 overflow, 0 console error, 0 หลุดอักษรจีน)

| Prompt ที่สั่ง (ภาษาไทย + สกิล Superpowers) | หน้าเว็บจริงที่ได้ (QA ผ่าน 10/10, 0 Console Error) |
|---|---|
| ![Pokemon Explorer Prompt](assets/pokemon-explorer-prompt.png) | ![Pokemon Explorer Web Output](assets/pokemon-explorer-output.png) |

### 2) เทสต์ Raw Terminal Benchmark (CLI เปล่า ไม่มี Tool Call / ไม่มี Superpowers)

> ภาพด้านล่างคือการยิงเบนช์มาร์กตรงผ่าน Terminal (`strata.exe` / `llama-server`) ด้วยพรอมพ์สั้น `Code`, `Prose` และ `Needle 14k` แบบ **ไม่ได้เปิด Tool Calling หรือ Agent Harness** เพื่อวัดเพดานความเร็วของแต่ละ Engine บน RTX 4060 Ti 8 GB + RAM 32 GB

![Raw Terminal Benchmark](assets/terminal-raw-benchmark.jpg)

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
   - แพตช์เฉพาะ `output.weight` (`Q8_0`, 540 MB) พร้อมคัดลอก `qwen4exp.*` metadata KVs ครบถ้วน เพื่อ mount ผ่าน `--native-head-gguf` โดยไม่ต้องเขียนทับไฟล์ GGUF 32 GB
   - ผลตรวจ: **0/8 หลุดอักษรจีน** ในพรอมพ์ภาษาไทย 8 หมวด, ยังแปลภาษาจีนได้เมื่อสั่งตรงๆ (`สวัสดี (你好) ขอบคุณ (谢谢)`), และ Tool Calling ผ่าน **6/6**
6. **SearXNG + จูน WSL2 ลดแรมจาก 1.68 GB → 500 MB:**

| ขั้นตอนจูน WSL2 (สำหรับ SearXNG Web Search) | RAM `vmmemWSL` บน Windows | RAM `used` ใน Ubuntu | Windows Free RAM |
|---|---:|---:|---:|
| เดิม (ไม่จูน, `systemd=true`, WSLg เปิด) | 1,679 MB | 724 MB | 1.54 GB |
| ปิด `systemd=false` + `.wslconfig` `memory=1GB` + `autoMemoryReclaim=gradual` | 973 MB | 499 MB | 3.53 GB |
| **+ ปิด WSLg (`guiApplications=false`)** | **647 MB** *(หดเหลือ **500.3 MB** ตอน idle!)* | **316 MB** *(Swap 0 MB)* | **4.37 GB** |

---

## โครงสร้างไฟล์ใน Repo

```text
.
├── assets/
│   ├── dsh-superpowers-104steps.png   # จบงานจริง Superpowers (104 steps, 40 tok/s, TTFT 4.4s, 5.1M tok, Cache 96%)
│   ├── dsh-session-stats.png          # สถิติกลางเซสชัน DeepSeek Harness (47 steps, 39 tok/s, TTFT 6.8s)
│   ├── pokemon-explorer-prompt.png    # Prompt ภาษาไทย 10 ข้อที่ใช้สั่งสร้างเว็บ Pokémon Explorer
│   ├── pokemon-explorer-output.png    # หน้าเว็บจริงที่โมเดลสร้าง (React + Vite + PokeAPI, QA ผ่าน 10/10)
│   ├── task-manager-processes.jpg     # งานจริง 63 steps 40 tok/s + strata 17.6 GB + VmmemWSL 500 MB
│   ├── task-manager-gpu.png           # RTX 4060 Ti 100%, 7.4/8.0 GB VRAM, NVMe 3%
│   └── terminal-raw-benchmark.jpg     # ตาราง Raw Terminal Benchmark (CLI เปล่า ไม่มี Tool Call)
├── configs/
│   ├── strata_iq4xs.example.json      # Config Strata (Wisp Thai + CPU Vision + 128K + PLE direct)
│   ├── dsh-provider.example.yml       # ตัวอย่าง Provider + Web Search สำหรับ DeepSeek Harness
│   ├── wslconfig.example              # C:\Users\<user>\.wslconfig (1GB + no WSLg + autoMemoryReclaim)
│   └── wsl.conf.example               # /etc/wsl.conf (systemd=false)
├── scripts/
│   ├── serve_strata.ps1               # สคริปต์รันหลัก (Strata + auto-start SearXNG, รองรับ -NoSearch)
│   ├── serve_llamacpp.ps1             # สคริปต์ Fallback (Unsloth llama.cpp จูนแล้ว)
│   ├── make_qwen4_profile.py          # สร้างไฟล์ profile_qwen4.bin (40x256 STRP v1)
│   └── verify_wisp_vision.py          # เทสต์หลุดจีน 8 ข้อ + bilingual + Vision + 6/6 Tool Calls
├── wisp/
│   └── build_wisp_head.py             # สร้าง wisp_thai_head_q8_0.gguf (Pure Python + NumPy)
└── searxng/
    ├── adapter.py                     # DeepSeek Search API (/v1/tools/search) -> Local SearXNG + Image intent
    ├── start.ps1                      # สตาร์ท SearXNG (8888) + Adapter (8181) ใน WSL2
    ├── stop.ps1                       # ปิด SearXNG + wsl --shutdown คืนแรมทันที
    └── stop.sh                        # หยุดโปรเซส searx.webapp + adapter.py ใน WSL
```

---

## วิธีติดตั้งและใช้งานทีละขั้นตอน (Windows + CUDA 13)

> ตัวอย่างด้านล่างใช้โฟลเดอร์หลัก `D:\AI\qwen4unc` (ปรับเป็นพาร์ทิชัน NVMe ของคุณได้ทุกที่)

### ขั้นที่ 1: เตรียม Strata Engine & โมเดล
1. ดาวน์โหลด **Strata v0.2.28** (`strata-q4-lite-...-windows-x86_64-cuda-cuda13.tar.gz` และ `strata-control-...-windows-x86_64.zip` จาก `Niko1221/Strata`) แตกไว้ที่ `D:\AI\qwen4unc\strata\`
2. ดาวน์โหลดไฟล์โมเดลไว้ที่ `D:\AI\qwen4unc\models\`:
   - `OpenUncensored_Qwen4-35B-A3B-Uncensored-IQ4_XS.gguf` (~30 GB, จาก `bartowski/OpenUncensored_Qwen4-35B-A3B-Uncensored-GGUF`)
   - `mmproj-Qwen4-35B-A3B-Uncensored-BF16.gguf` (~861 MB, สำหรับ Vision)
3. แตกไฟล์ GGUF เป็น Trunk 40 layers + Pack metadata (ใช้ Python ที่มากับ Strata):
   ```powershell
   $PY = "D:\AI\qwen4unc\strata\python\python.exe"
   & $PY D:\AI\qwen4unc\strata\tools\qwen4_split_gguf.py `
       --src D:\AI\qwen4unc\models\OpenUncensored_Qwen4-35B-A3B-Uncensored-IQ4_XS.gguf `
       --out D:\AI\qwen4unc\strata_iq4xs\qwen4-iq4xs-trunk40.gguf

   & $PY D:\AI\qwen4unc\strata\tools\iq_pack.py `
       --compat-bf16 `
       D:\AI\qwen4unc\strata_iq4xs\qwen4-iq4xs-trunk40.gguf `
       D:\AI\qwen4unc\strata_iq4xs\pack
   ```
4. สร้างไฟล์ Expert Profile สำหรับ Qwen4 (`40x256`):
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

---

## ปัญหาที่พบบ่อย & วิธีแก้ (Known Pitfalls)

- **Strata แจ้ง `native dense: duplicate tensor blk.0.ffn_down_shexp.weight`:** ต้องส่ง `--native-dense-gguf` ชี้ไปที่ `qwen4-iq4xs-trunk40.gguf` คู่กับ `--native` ด้วยเสมอ (ห้ามปล่อยให้มันไปอ่านซ้ำจาก `--ple-gguf`)
- **Strata ปฏิเสธ `expert-profile.bin` ที่แถมมา:** ไฟล์ที่แถมมาเป็นขนาด `48x512` (Flash-Next) — ต้องใช้ `scripts/make_qwen4_profile.py` สร้าง `40x256` สำหรับ Qwen4
- **`--native-head-gguf` แจ้ง `missing general.architecture`:** หัวไฟล์ต้องมี metadata `qwen4exp.*` ครบถ้วน (สคริปต์ `wisp/build_wisp_head.py` ใน Repo นี้คัดลอก non-tokenizer KVs จากไฟล์ต้นฉบับให้ครบอัตโนมัติแล้ว)
- **DeepSeek Harness แจ้ง `model ... does not declare image input`:** เพิ่ม `input: [text, image]` ใต้โมเดลใน `cordis.patch.yml` (ตาม `configs/dsh-provider.example.yml`) แล้วเปิด Session ใหม่
- **`llama.cpp` วิ่งบน CPU เฉยๆ (13–15 tok/s):** ไฟล์ zip ของ Unsloth CUDA 13 ไม่มี `cublas64_13.dll` และ `cublasLt64_13.dll` ต้องแตกจาก wheel `nvidia-cublas` 13.10 มาวางข้าง `llama-server.exe`
- **รันงานหนักอื่นใน WSL2 (เช่น Ghidra / Docker):** อย่าลืมเพิ่ม `memory=` ใน `.wslconfig` ชั่วคราวก่อนรัน เพราะไฟล์ตัวอย่างล็อกไว้ที่ `1GB`

---

## Credits
- **Strata Inference Engine:** [Niko1221/Strata](https://github.com/Niko1221/Strata)
- **Wisp v3.3 Thai Anti-Hanzi-Leak Method & Calibration Activations:** [centillex/Qwen4-35B-A3B-TH-GGUF](https://huggingface.co/centillex/Qwen4-35B-A3B-TH-GGUF)
- **Qwen4-35B-A3B Uncensored GGUF (`IQ4_XS`):** [bartowski/OpenUncensored_Qwen4-35B-A3B-Uncensored-GGUF](https://huggingface.co/bartowski/OpenUncensored_Qwen4-35B-A3B-Uncensored-GGUF) / [OpenUncensored](https://huggingface.co/OpenUncensored)
- **SearXNG:** [searxng/searxng](https://github.com/searxng/searxng)
