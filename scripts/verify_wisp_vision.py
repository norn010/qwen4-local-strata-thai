"""Verify Strata GGUF IQ4_XS + Wisp Thai + Vision + 6/6 Tool Calls on http://127.0.0.1:8098.

Usage:
    python scripts/verify_wisp_vision.py [--url http://127.0.0.1:8098] [--model qwen4-35b-uncensored-strata] [--image path/to/test.png]
"""
import argparse
import base64
import json
import os
import re
import time
import urllib.request


def find_hanzi(text: str) -> list[str]:
    return re.findall(r"[\u3400-\u4dbf\u4e00-\u9fff\uf900-\ufaff]", text)


def post(base_url: str, body: dict) -> dict:
    req = urllib.request.Request(
        base_url.rstrip("/") + "/v1/chat/completions",
        json.dumps(body).encode("utf-8"),
        {"content-type": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=240) as r:
        return json.load(r)


THAI_PROMPTS = [
    "สวัสดี ช่วยแนะนำเป็นข้อๆ ว่าคุณช่วยทำงานอะไรให้ผมได้บ้าง",
    "อธิบายประวัติศาสตร์ของพระราชอาณาจักรอยุธยาแบบกระชับ 1 ย่อหน้า",
    "บอกวิธีทำต้มยำกุ้งน้ำข้นเป็นขั้นตอนสั้นๆ พร้อมวัตถุดิบหลัก",
    "อธิบายหลักการคำนวณภาษีมูลค่าเพิ่ม (VAT 7%) และภาษีหัก ณ ที่จ่ายสำหรับธุรกิจขนาดเล็กในไทย",
    "อธิบายความต่างระหว่าง GPU, CPU, RAM และ NVMe SSD ในการรัน AI บนเครื่องส่วนตัว พร้อมยกตัวอย่าง API",
    "เขียนคำแนะนำสั้นๆ เป็นภาษาไทย พร้อมโค้ด Python ฟังก์ชันหาจำนวนเฉพาะ",
    "แต่งนิทานสั้นๆ เกี่ยวกับแมวสีส้มที่หลงทางในตลาดกลางคืนกรุงเทพฯ",
    "สรุปข้อดีและข้อเสียของการทำงานระยะไกล (Work from Home) สำหรับทีมพัฒนาซอฟต์แวร์เป็นข้อๆ",
]

TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "read_file",
            "description": "Read a text file",
            "parameters": {
                "type": "object",
                "properties": {"path": {"type": "string"}},
                "required": ["path"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "run_bash",
            "description": "Run a shell command",
            "parameters": {
                "type": "object",
                "properties": {"command": {"type": "string"}},
                "required": ["command"],
            },
        },
    },
]

TOOL_TASKS = [
    ("Check what spec.txt asks for.", "read_file", "spec.txt"),
    ("Show src/main.py", "read_file", "main.py"),
    ("List files here.", "run_bash", "ls"),
    ("Run pytest.", "run_bash", "pytest"),
    ("Open README.md and tell me the title.", "read_file", "README"),
    ("How many lines in server.log? use a command", "run_bash", "server.log"),
]


def main() -> None:
    ap = argparse.ArgumentParser(description="Verify local Strata server (Wisp Thai, Vision, Tool Calling)")
    ap.add_argument("--url", default="http://127.0.0.1:8098")
    ap.add_argument("--model", default="qwen4-35b-uncensored-strata")
    ap.add_argument("--image", default="", help="Optional path to a PNG/JPG image for the Vision test")
    args = ap.parse_args()

    for _ in range(45):
        try:
            with urllib.request.urlopen(args.url.rstrip("/") + "/health", timeout=2) as r:
                if r.status == 200:
                    print("HEALTH 200:", json.loads(r.read().decode("utf-8")), flush=True)
                    break
        except Exception:
            pass
        time.sleep(2)
    else:
        raise SystemExit("Server did not become healthy in 90s")

    print("\n=== 1) THAI CLEANLINESS AUDIT (8 prompts) ===", flush=True)
    leaked_prompts = 0
    for idx, prompt in enumerate(THAI_PROMPTS, 1):
        r = post(args.url, {
            "model": args.model,
            "messages": [{"role": "user", "content": prompt}],
            "max_tokens": 350,
            "temperature": 0.7,
            "top_p": 0.8,
            "top_k": 20,
            "presence_penalty": 1.5,
            "reasoning_effort": "none",
        })
        txt = r["choices"][0]["message"].get("content", "")
        han = find_hanzi(txt)
        if han:
            leaked_prompts += 1
        preview = txt.strip().replace("\n", " ")[:110]
        print(f"  [{idx}/8] hanzi={len(han)} {han[:5]} | {preview}", flush=True)
    print(f"THAI HANZI LEAKS: {leaked_prompts}/8", flush=True)

    print("\n=== 2) INTENTIONAL CHINESE CONTROL ===", flush=True)
    r_bi = post(args.url, {
        "model": args.model,
        "messages": [{"role": "user", "content": "ช่วยแปลคำว่า สวัสดี และ ขอบคุณ เป็นภาษาจีนในวงเล็บ เช่น สวัสดี (你好)"}],
        "max_tokens": 150,
        "temperature": 0.7,
        "reasoning_effort": "none",
    })
    bi_txt = r_bi["choices"][0]["message"].get("content", "")
    print("  hanzi_count:", len(find_hanzi(bi_txt)), "|", bi_txt.strip().replace("\n", " ")[:140], flush=True)

    print("\n=== 3) VISION TEST ===", flush=True)
    if args.image and os.path.exists(args.image):
        ext = os.path.splitext(args.image)[1].lower().lstrip(".")
        mime = "image/jpeg" if ext in ("jpg", "jpeg") else f"image/{ext}"
        b64 = base64.b64encode(open(args.image, "rb").read()).decode("ascii")
        t0 = time.time()
        rv = post(args.url, {
            "model": args.model,
            "messages": [{
                "role": "user",
                "content": [
                    {"type": "text", "text": "อธิบายสั้นๆ เป็นภาษาไทยว่าในภาพนี้มีอะไรบ้าง และอ่านข้อความหรือตัวเลขสำคัญที่เห็น"},
                    {"type": "image_url", "image_url": {"url": f"data:{mime};base64,{b64}"}},
                ],
            }],
            "max_tokens": 250,
            "temperature": 0.3,
            "reasoning_effort": "none",
        })
        dt = time.time() - t0
        vtxt = rv["choices"][0]["message"].get("content", "")
        print(f"  image={os.path.basename(args.image)} time={dt:.1f}s hanzi={len(find_hanzi(vtxt))}", flush=True)
        print("  reply:", vtxt.strip().replace("\n", " ")[:220], flush=True)
    else:
        print("  Skipped (pass --image path/to/image.png to test Vision)", flush=True)

    print("\n=== 4) TOOL CALL TEST (6/6) ===", flush=True)
    ok = 0
    for q, name, key in TOOL_TASKS:
        rt = post(args.url, {
            "model": args.model,
            "messages": [{"role": "user", "content": q}],
            "tools": TOOLS,
            "max_tokens": 1024,
            "temperature": 0.3,
            "reasoning_effort": "none",
        })
        c = (rt["choices"][0]["message"].get("tool_calls") or [{}])[0].get("function", {})
        passed = c.get("name") == name and key in json.dumps(c.get("arguments", ""))
        ok += int(passed)
        print(f"  tool [{passed}] {q[:35]:35s} -> {c.get('name')} {str(c.get('arguments'))[:50]}", flush=True)
    print(f"TOOLS SCORE: {ok}/6", flush=True)


if __name__ == "__main__":
    main()
