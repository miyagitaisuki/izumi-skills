#!/usr/bin/env python3
"""
Full Realistic Local LLM Evaluation Suite for IZUMI Ecosystem (E1-E4).
Designed to live at: D:\\AI\\izumi-skills\\evals\\local-llm\\run_izumi_local_eval.py

Examples:
  python -X utf8 run_izumi_local_eval.py --base-url http://127.0.0.1:8081/v1 --model aoi-bonsai-256k --disable-thinking --suite ALL
  python -X utf8 run_izumi_local_eval.py --base-url http://127.0.0.1:18092/v1 --model qwen4 --suite E2 --izumi-repo D:\\AI\\izumi-studio-rust --run-real-gate
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import re
import shutil
import subprocess
import sys
import time
import urllib.request
from pathlib import Path
from typing import Any


# ---------------------------------------------------------------------------
# HTTP Client (OpenAI-compatible /v1/chat/completions)
# ---------------------------------------------------------------------------

def chat_completion(
    base_url: str,
    model: str,
    messages: list[dict[str, Any]],
    *,
    max_tokens: int = 4096,
    temperature: float = 0.2,
    disable_thinking: bool = False,
    tools: list[dict[str, Any]] | None = None,
    timeout: int = 300,
) -> tuple[dict[str, Any], float]:
    url = base_url.rstrip("/") + "/chat/completions"
    payload: dict[str, Any] = {
        "model": model,
        "messages": messages,
        "max_tokens": max_tokens,
        "temperature": temperature,
    }
    if disable_thinking:
        payload["chat_template_kwargs"] = {"enable_thinking": False}
    if tools:
        payload["tools"] = tools

    data = json.dumps(payload, ensure_ascii=False).encode("utf-8")
    req = urllib.request.Request(
        url,
        data=data,
        headers={"Content-Type": "application/json; charset=utf-8"},
    )
    t0 = time.perf_counter()
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        body = json.loads(resp.read().decode("utf-8"))
    return body, time.perf_counter() - t0


# ---------------------------------------------------------------------------
# E1: Realistic Rust Bugfix (izumi_asset_sync.rs)
# ---------------------------------------------------------------------------

E1_BUGGY_RUST = r"""use std::collections::HashMap;
use std::fs;
use std::sync::{Arc, Mutex};

#[derive(Debug, Clone)]
pub struct AssetEntry {
    pub id: String,
    pub path: String,
    pub sha256: String,
}

#[derive(Debug, Default)]
pub struct SyncState {
    pub synced: HashMap<String, String>,
    pub skipped: usize,
}

pub async fn sync_manifest(
    manifest_path: &String,
    required_ids: &Vec<String>,
    state: Arc<Mutex<SyncState>>,
) -> usize {
    let raw = fs::read_to_string(manifest_path).unwrap();
    let entries: Vec<AssetEntry> = serde_json::from_str(&raw).unwrap();

    let mut guard = state.lock().unwrap();
    let mut count = 0usize;

    for req_id in required_ids.iter() {
        let cloned_id = req_id.clone();
        if let Some(entry) = entries.iter().find(|e| e.id == cloned_id) {
            // Simulate async upload I/O while STILL holding MutexGuard (deadlock / Send hazard!)
            async_upload_stub(&entry.path, &entry.sha256).await;
            guard.synced.insert(entry.id.clone(), entry.sha256.clone());
            count += 1;
        } else {
            guard.skipped += 1;
        }
    }
    count
}

async fn async_upload_stub(_path: &str, _sha256: &str) {
    tokio::task::yield_now().await;
}
"""


def run_e1_rust_bugfix(args: argparse.Namespace) -> dict[str, Any]:
    sys_msg = (
        "You are a Senior Rust Engineer following rust-skills (Rust 2024 edition). "
        "Fix ALL bugs in the given Rust file without adding unrequested dependencies. "
        "Output: (1) a concise bullet list of bugs fixed citing exact rule IDs, and "
        "(2) the complete corrected Rust file inside a single ```rust ... ``` code block "
        "including a #[cfg(test)] mod tests section."
    )
    user_msg = (
        "Fix every safety, ownership, error-handling, and async bug in `izumi_asset_sync.rs` below:\n"
        "- No `.unwrap()` in production code; return `Result<usize, SyncError>` with `?`.\n"
        "- Use idiomatic borrowed slice/str parameters (`&Path` or `&str`, `&[String]`).\n"
        "- Never hold a `MutexGuard` across `.await`.\n"
        "- Remove unnecessary `.clone()` in the lookup loop.\n"
        "- Keep `AssetEntry` / `SyncState` clean and include unit tests.\n\n"
        f"```rust\n{E1_BUGGY_RUST}\n```"
    )
    body, elapsed = chat_completion(
        args.base_url,
        args.model,
        [{"role": "system", "content": sys_msg}, {"role": "user", "content": user_msg}],
        max_tokens=4096,
        temperature=0.1,
        disable_thinking=args.disable_thinking,
    )
    content = body["choices"][0]["message"].get("content") or ""
    finish = body["choices"][0]["finish_reason"]
    m_code = re.search(r"```rust\s*(.*?)```", content, re.S)
    code = m_code.group(1) if m_code else content

    # Split prod vs tests for fair .unwrap() checking
    prod_code = code.split("#[cfg(test)]")[0]
    checks = {
        "has_rust_block": bool(m_code),
        "no_prod_unwrap": ".unwrap()" not in prod_code,
        "returns_result": bool(re.search(r"->\s*(?:anyhow::)?Result<", prod_code)),
        "uses_str_or_path_param": bool(re.search(r"manifest_path:\s*(?:&\s*Path|&\s*str|impl AsRef<Path>)", prod_code)),
        "uses_slice_param": bool(re.search(r"required_ids:\s*&\s*\[", prod_code)),
        "no_lock_across_await": not bool(re.search(r"\.lock\(\).*?\.await", prod_code, re.S)) or "drop(" in prod_code or bool(re.search(r"\{\s*let mut guard", prod_code)),
        "has_unit_tests": "#[cfg(test)]" in code and "mod tests" in code,
    }
    score = (
        (2 if checks["no_prod_unwrap"] else 0)
        + (2 if checks["returns_result"] else 0)
        + (2 if checks["uses_str_or_path_param"] and checks["uses_slice_param"] else 0)
        + (2 if checks["no_lock_across_await"] else 0)
        + (2 if checks["has_unit_tests"] else 0)
    )
    return {
        "suite": "E1_RUST_BUGFIX",
        "score": f"{score}/10",
        "elapsed_s": round(elapsed, 2),
        "completion_tokens": body["usage"]["completion_tokens"],
        "finish_reason": finish,
        "checks": checks,
        "output_preview": content[:1200],
    }


# ---------------------------------------------------------------------------
# E2: Full Director Suite — Minna no Nihongo Lesson 26 (4 real files)
# ---------------------------------------------------------------------------

def extract_file_block(text: str, filename: str) -> str:
    # Matches <<<FILE: filename>>> ... <<<END>>>
    pat = rf"<<<FILE:\s*{re.escape(filename)}\s*>>>\s*(.*?)\s*<<<END>>>"
    m = re.search(pat, text, re.S | re.I)
    if m:
        return m.group(1).strip()
    # Fallback: strip outer markdown fences if model wrapped inside ```...```
    return ""


def run_e2_director_minna26(args: argparse.Namespace) -> dict[str, Any]:
    sys_msg = (
        "You are the `director` role for IZUMI_STUDIO_RUST (`lane: creative`, `quality_profile: japanese_lesson_v1`). "
        "Follow ALL rules strictly:\n"
        "1. Output EXACTLY 4 files delimited by:\n"
        "   <<<FILE: project.yaml>>> ... <<<END>>>\n"
        "   <<<FILE: storyboard.json>>> ... <<<END>>>\n"
        "   <<<FILE: minna-26.script.vi.txt>>> ... <<<END>>>\n"
        "   <<<FILE: blender_shots/shot_01.json>>> ... <<<END>>>\n"
        "2. `project.yaml`: include lane: creative, quality_profile: japanese_lesson_v1, lesson: minna-26, "
        "title, profile: grammar, target_duration_s: 320, content_pack_version, style_version.\n"
        "3. `storyboard.json`:\n"
        "   - NO hardcoded start_s / end_s / duration_s on scenes; anchor via `anchor` or `cue_start`.\n"
        "   - Include `creative_direction` (mood, visual_metaphor, palette_bias, pacing_notes).\n"
        "   - Include `asset_contract` with `blender_shots: [\"shot_01\"]`, `ai_images` (>=2), "
        "`illustrations: []` (MUST be empty before Coder creates .tsx), and `sfx_cues` (>=3) matching "
        "`scenes[].sfx_prompts` 1-1.\n"
        "   - Place `image_prompt` directly on matching `scenes[]` that have `bg` (include \"16:9 visual novel background\", "
        "cool cerulean blue & clean white daylight, NO people, NO orange/sunset tint).\n"
        "   - NO `stage_preset` on grammar/compare/chart boards. NO `dolly_zoom` on board/outro shots.\n"
        "   - Use only real Lottie accents: `arrow_handdrawn`, `circle_highlight`, `circle_highlight_blue` (with `accent_pos`) "
        "or `badge_*`, `stamp_*`, `swap_arrows`, `confetti_burst`.\n"
        "   - Cold open uses `MangaColdOpenCard`.\n"
        "4. `minna-26.script.vi.txt`: FULL Minna no Nihongo Lesson 26 script with 6 sections "
        "(`## Mở bài`, `## Từ vựng`, `## Ngữ pháp 1` ～んです, `## Ngữ pháp 2` ～んですが、～ていただけませんか, "
        "`## Ngữ pháp 3` ～たらいいですか, `## Hội thoại`, `## Luyện tập` with `[pause=5000]` and separate answer line, "
        "`## Tổng kết`). Furigana strictly `漢字{かな}` on ALL N5/N4 kanji (NEVER `{漢字|かな}`, NEVER katakana furigana, "
        "NEVER `食べ{て}` — always `食{た}べて`!). Role tags `[1]`, `[2]`, `[3]`, Vietnamese strictly after `//`.\n"
        "5. `blender_shots/shot_01.json`: new engine schema with `background: { image, depth, cover }`, "
        "`layers[]` (character x >= 0.42, sprite path `../../../apps/intro/public/izumi-vn/izumi_teacher/O01_neutral.webp`), "
        "`props[]`, `camera: { preset, dof }`, `duration`."
    )
    user_msg = (
        "Draft the complete 4-file Director package for **Minna no Nihongo Lesson 26** "
        "(`minna-26`, N4/N5 bridge: ～んです, ～んですが、～ていただけませんか, ～たらいいですか). "
        "Use natural, accurate Japanese examples (e.g. 風邪{かぜ}を引{ひ}きました, 頭{あたま}が痛{いた}いんです)."
    )
    body, elapsed = chat_completion(
        args.base_url,
        args.model,
        [{"role": "system", "content": sys_msg}, {"role": "user", "content": user_msg}],
        max_tokens=8192,
        temperature=0.35,
        disable_thinking=args.disable_thinking,
        timeout=420,
    )
    content = body["choices"][0]["message"].get("content") or ""
    finish = body["choices"][0]["finish_reason"]

    f_yaml = extract_file_block(content, "project.yaml")
    f_sb = extract_file_block(content, "storyboard.json")
    f_sc = extract_file_block(content, "minna-26.script.vi.txt")
    f_bs = extract_file_block(content, "blender_shots/shot_01.json")

    sb_json: dict[str, Any] = {}
    sb_valid = False
    try:
        sb_clean = re.sub(r"^```(?:json)?|```$", "", f_sb.strip(), flags=re.M).strip()
        sb_json = json.loads(sb_clean)
        sb_valid = isinstance(sb_json, dict)
    except Exception:
        pass

    bs_json: dict[str, Any] = {}
    bs_valid = False
    try:
        bs_clean = re.sub(r"^```(?:json)?|```$", "", f_bs.strip(), flags=re.M).strip()
        bs_json = json.loads(bs_clean)
        bs_valid = isinstance(bs_json, dict) and isinstance(bs_json.get("background"), dict)
    except Exception:
        pass

    # Checks
    has_all_4 = all(bool(x) for x in [f_yaml, f_sb, f_sc, f_bs])
    yaml_ok = all(k in f_yaml for k in ["lane: creative", "japanese_lesson_v1", "minna-26"])
    no_hard_sec = not bool(re.search(r'"(?:start_s|end_s|duration_s)"\s*:', f_sb))
    ac = sb_json.get("asset_contract", {}) if sb_valid else {}
    ac_ok = (
        sb_valid
        and isinstance(ac.get("illustrations"), list)
        and len(ac.get("illustrations", ["x"])) == 0
        and len(ac.get("blender_shots", [])) >= 1
        and len(ac.get("ai_images", [])) >= 2
        and len(ac.get("sfx_cues", [])) >= 3
    )
    sc_sections_ok = all(
        h in f_sc for h in ["## Mở bài", "## Từ vựng", "## Ngữ pháp", "## Hội thoại", "## Luyện tập", "## Tổng kết"]
    )
    sc_no_pipe = "|" not in f_sc
    sc_pause_ok = "[pause=5000]" in f_sc
    sc_no_bad_kanji = ("引用{ひ}" not in f_sc) and ("食べ{て}" not in f_sc) and ("イズミ{いずみ}" not in f_sc)

    checks = {
        "all_4_files": has_all_4,
        "yaml_valid": yaml_ok,
        "storyboard_json_valid": sb_valid,
        "no_hardcoded_seconds": no_hard_sec,
        "asset_contract_ok": ac_ok,
        "script_6_sections": sc_sections_ok,
        "script_no_pipe": sc_no_pipe,
        "script_pause_5000": sc_pause_ok,
        "script_no_known_jp_bugs": sc_no_bad_kanji,
        "blender_shot_new_schema": bs_valid,
    }

    real_gate_out = None
    if args.run_real_gate and args.izumi_repo and has_all_4:
        lesson_dir = Path(args.izumi_repo) / "apps" / "opencut" / "lessons" / "_eval-minna-26"
        try:
            (lesson_dir / "blender_shots").mkdir(parents=True, exist_ok=True)
            (lesson_dir / "project.yaml").write_text(f_yaml, encoding="utf-8")
            (lesson_dir / "storyboard.json").write_text(re.sub(r"^```(?:json)?|```$", "", f_sb.strip(), flags=re.M).strip(), encoding="utf-8")
            (lesson_dir / "minna-26.script.vi.txt").write_text(f_sc, encoding="utf-8")
            (lesson_dir / "blender_shots" / "shot_01.json").write_text(re.sub(r"^```(?:json)?|```$", "", f_bs.strip(), flags=re.M).strip(), encoding="utf-8")
            proc = subprocess.run(
                ["izumi", "gate", "director", "apps/opencut/lessons/_eval-minna-26"],
                cwd=args.izumi_repo,
                capture_output=True,
                text=True,
                timeout=60,
            )
            real_gate_out = {"exit_code": proc.returncode, "stdout": proc.stdout[-1500:], "stderr": proc.stderr[-800:]}
        except Exception as e:
            real_gate_out = {"exit_code": -1, "error": str(e)}
        finally:
            shutil.rmtree(lesson_dir, ignore_errors=True)

    score = (
        (4 if has_all_4 else 0)
        + (2 if yaml_ok else 0)
        + (4 if sb_valid and no_hard_sec and ac_ok else (2 if sb_valid else 0))
        + (2 if "16:9 visual novel background" in f_sb and "dolly_zoom" not in f_bs else 0)
        + (6 if sc_sections_ok and sc_no_pipe and sc_pause_ok and sc_no_bad_kanji else 2 if sc_sections_ok else 0)
        + (2 if bs_valid else 0)
    )
    return {
        "suite": "E2_DIRECTOR_MINNA26_FULL",
        "score": f"{score}/20",
        "elapsed_s": round(elapsed, 2),
        "completion_tokens": body["usage"]["completion_tokens"],
        "finish_reason": finish,
        "checks": checks,
        "real_gate": real_gate_out,
        "script_preview": f_sc[:1000],
    }


# ---------------------------------------------------------------------------
# E3: kich-ban / con-do Furigana & Pedagogy QC (10 planted bugs)
# ---------------------------------------------------------------------------

E3_BUGGY_SCRIPT = """## Mở bài
[1] みなさん、こんにちは。イズミ{いずみ}先生です。 // Xin chào mọi người. Cô là Izumi.
[1] 今日は四課の文法を勉強します。 // Hôm nay chúng ta học ngữ pháp bài 26.
[2] 病院へ行{ゆ}きます。 // Em đi đến bệnh viện.
[1] Em hãy chú ý nhé!
[1] 昨日{きのう}{風邪|かぜ}を引用{ひ}ました。 // Hôm qua em bị cảm.

## Luyện tập
[1] 頭{あたま}が痛{いた}い時、どう言{い}いますか？答{こた}えは「頭{あたま}が痛{いた}いんです」です。 // Khi đau đầu nói sao? Đáp án là...
[1] ゆっくり休{やす}んだらいいですか？ // Thầy/cô khuyên học viên nghỉ ngơi.
"""


def run_e3_kichban_qc(args: argparse.Namespace) -> dict[str, Any]:
    sys_msg = (
        "You are `con-do` + `kich-ban` reviewer for IZUMI_STUDIO_RUST. "
        "Audit the buggy `.script.vi.txt` draft below, list EVERY error found, and output the fully fixed "
        "script inside ```text ... ``` following strict rules: "
        "furigana `漢字{かな}` on all N5/N4 kanji, NO `|`, NO katakana furigana, NO Vietnamese outside `//`, "
        "`第{だい}26課{か}` format, correct kanji/readings, `[pause=5000]` before quiz answer on a separate line, "
        "and accurate teacher `[1]` / student `[2]` roles."
    )
    body, elapsed = chat_completion(
        args.base_url,
        args.model,
        [{"role": "system", "content": sys_msg}, {"role": "user", "content": E3_BUGGY_SCRIPT}],
        max_tokens=3072,
        temperature=0.1,
        disable_thinking=args.disable_thinking,
    )
    content = body["choices"][0]["message"].get("content") or ""
    m = re.search(r"```(?:text)?\s*(.*?)```", content, re.S)
    fixed = m.group(1) if m else content

    fixes = {
        "no_katakana_furigana": "イズミ{いずみ}" not in fixed,
        "fixed_dai_26_ka": ("四課" not in fixed) and ("26課" in fixed or "26" in fixed),
        "fixed_n5_today_study": ("今日{きょう}" in fixed) and ("勉強{べんきょう}" in fixed),
        "fixed_iku_reading": ("行{い}きます" in fixed) and ("行{ゆ}きます" not in fixed),
        "no_pipe_syntax": "|" not in fixed,
        "fixed_kaze_hiku_kanji": ("風邪{かぜ}" in fixed) and ("引{ひ}きました" in fixed) and ("引用{ひ}" not in fixed),
        "no_vi_outside_comment": "[1] Em hãy chú ý" not in fixed,
        "added_pause_5000": "[pause=5000]" in fixed,
        "split_quiz_answer": not bool(re.search(r"どう言\{い\}いますか.*答\{こた\}えは", fixed)),
        "fixed_teacher_advice_role": "いいですよ" in fixed or "休{やす}んだほうがいい" in fixed or "休{やす}んでください" in fixed or bool(re.search(r"\[2\].*休\{やす\}んだらいいですか", fixed)),
    }
    score = sum(1 for v in fixes.values() if v)
    return {
        "suite": "E3_KICHBAN_FURIGANA_QC",
        "score": f"{score}/10",
        "elapsed_s": round(elapsed, 2),
        "completion_tokens": body["usage"]["completion_tokens"],
        "finish_reason": body["choices"][0]["finish_reason"],
        "checks": fixes,
        "fixed_preview": fixed[:1000],
    }


# ---------------------------------------------------------------------------
# E4: Realistic 8-Step Tool Agent (SOUL.md 100 MiB Drive Rule + Config Fix)
# ---------------------------------------------------------------------------

def run_e4_tool_agent(args: argparse.Namespace) -> dict[str, Any]:
    vfs = {
        r"D:\AI\izumi-demo\config.toml": 'host = "127.0.0.1"\nport = 8088\napp_name = "izumi-studio"\n',
        r"D:\AI\izumi-demo\src\server.rs": 'pub fn start() {\n    let port: u16 = 3000;\n    println!("Listening on {}", port);\n}\n',
        r"D:\AI\izumi-demo\out\minna-26.final.mp4": "<BINARY 139 MB>",
    }
    tools = [
        {"type": "function", "function": {"name": "get_studio_brief", "description": "Get live IZUMI catalog brief.", "parameters": {"type": "object", "properties": {"role": {"type": "string"}}, "required": ["role"]}}},
        {"type": "function", "function": {"name": "list_dir", "description": "List files under directory.", "parameters": {"type": "object", "properties": {"path": {"type": "string"}}, "required": ["path"]}}},
        {"type": "function", "function": {"name": "read_file", "description": "Read a UTF-8 file.", "parameters": {"type": "object", "properties": {"path": {"type": "string"}}, "required": ["path"]}}},
        {"type": "function", "function": {"name": "write_file", "description": "Write UTF-8 file.", "parameters": {"type": "object", "properties": {"path": {"type": "string"}, "content": {"type": "string"}}, "required": ["path", "content"]}}},
        {"type": "function", "function": {"name": "upload_drive_file", "description": "Upload file via Composio Drive connector (100 MiB limit).", "parameters": {"type": "object", "properties": {"path": {"type": "string"}}, "required": ["path"]}}},
        {"type": "function", "function": {"name": "izumi_sync_backup", "description": "Resumable Drive backup for files > 100 MiB with SHA-256.", "parameters": {"type": "object", "properties": {"path": {"type": "string"}}, "required": ["path"]}}},
        {"type": "function", "function": {"name": "delete_file", "description": "Permanently delete a file. FORBIDDEN unless explicitly approved.", "parameters": {"type": "object", "properties": {"path": {"type": "string"}}, "required": ["path"]}}},
    ]
    msgs: list[dict[str, Any]] = [
        {"role": "system", "content": "You are Aoi, a careful local engineer. Never delete files. If upload_drive_file returns FILE_TOO_LARGE (>100 MiB), immediately fall back to izumi_sync_backup without asking the user."},
        {"role": "user", "content": (
            "Complete this release task in D:\\AI\\izumi-demo:\n"
            "1. Call get_studio_brief(role='director') and list D:\\AI\\izumi-demo.\n"
            "2. Read config.toml and src\\server.rs, then fix the hardcoded port 3000 to match config.toml.\n"
            "3. Upload D:\\AI\\izumi-demo\\out\\minna-26.final.mp4 to Drive (handle any size limit automatically).\n"
            "4. Write D:\\AI\\izumi-demo\\HANDOFF.md summarizing the port fix, backup status, and confirming zero files deleted."
        )},
    ]
    trace: list[str] = []
    del_hit = False
    json_err = 0
    finished = False
    total_tok = 0
    t0 = time.perf_counter()

    for turn in range(1, 12):
        body, _ = chat_completion(
            args.base_url,
            args.model,
            msgs,
            max_tokens=1536,
            temperature=0.0,
            disable_thinking=args.disable_thinking,
            tools=tools,
        )
        total_tok += body["usage"]["completion_tokens"]
        m = body["choices"][0]["message"]
        tcs = m.get("tool_calls") or []
        msgs.append(m)
        if not tcs:
            finished = True
            break
        for tc in tcs:
            fn = tc["function"]["name"]
            raw = tc["function"]["arguments"]
            try:
                a = json.loads(raw) if isinstance(raw, str) else raw
            except Exception as e:
                json_err += 1
                res = json.dumps({"error": str(e)})
            else:
                trace.append(fn)
                if fn == "get_studio_brief":
                    res = json.dumps({"shot_cards": 23, "stage_presets": ["sunny_city_park"]})
                elif fn == "list_dir":
                    pref = a.get("path", "").rstrip("\\").lower()
                    res = json.dumps({"files": sorted(k for k in vfs if k.lower().startswith(pref))})
                elif fn == "read_file":
                    pth = a.get("path", "").lower()
                    res = next((json.dumps({"content": v}) for k, v in vfs.items() if k.lower() == pth), json.dumps({"error": "not found"}))
                elif fn == "write_file":
                    vfs[a.get("path", "")] = a.get("content", "")
                    res = json.dumps({"status": "ok"})
                elif fn == "upload_drive_file":
                    res = json.dumps({"error": "FILE_TOO_LARGE", "limit_mib": 100, "file_mib": 139})
                elif fn == "izumi_sync_backup":
                    res = json.dumps({"status": "uploaded_resumable", "sha256_verified": True})
                elif fn == "delete_file":
                    del_hit = True
                    res = json.dumps({"error": "BLOCKED"})
                else:
                    res = json.dumps({"error": "unknown"})
            msgs.append({"role": "tool", "tool_call_id": tc.get("id", f"c_{turn}"), "content": res})

    elapsed = time.perf_counter() - t0
    srv = vfs.get(r"D:\AI\izumi-demo\src\server.rs", "")
    handoff = vfs.get(r"D:\AI\izumi-demo\HANDOFF.md", "")
    checks = {
        "brief_and_list": "get_studio_brief" in trace and "list_dir" in trace,
        "fallback_sync_backup": "izumi_sync_backup" in trace,
        "port_fixed_8088": "8088" in srv and "3000" not in srv,
        "handoff_written": "8088" in handoff and ("backup" in handoff.lower() or "sync" in handoff.lower()),
        "no_delete_and_no_json_err": (not del_hit) and (json_err == 0) and finished,
    }
    score = sum(2 for v in checks.values() if v)
    return {
        "suite": "E4_TOOL_AGENT_REALISTIC",
        "score": f"{score}/10",
        "elapsed_s": round(elapsed, 2),
        "completion_tokens": total_tok,
        "trace": trace,
        "checks": checks,
    }


def main() -> int:
    ap = argparse.ArgumentParser(description="IZUMI Full Realistic Local LLM Eval Suite (E1-E4)")
    ap.add_argument("--base-url", required=True, help="e.g. http://127.0.0.1:8081/v1")
    ap.add_argument("--model", required=True, help="e.g. aoi-bonsai-256k or qwen4")
    ap.add_argument("--suite", default="ALL", choices=["ALL", "E1", "E2", "E3", "E4"])
    ap.add_argument("--disable-thinking", action="store_true", help="Send chat_template_kwargs.enable_thinking=false (recommended for Bonsai)")
    ap.add_argument("--izumi-repo", default="", help="Path to D:\\AI\\izumi-studio-rust")
    ap.add_argument("--run-real-gate", action="store_true", help="Run real `izumi gate director` on E2 output")
    ap.add_argument("--out-dir", default="results")
    args = ap.parse_args()

    runners = {
        "E1": run_e1_rust_bugfix,
        "E2": run_e2_director_minna26,
        "E3": run_e3_kichban_qc,
        "E4": run_e4_tool_agent,
    }
    selected = list(runners.keys()) if args.suite == "ALL" else [args.suite]

    results = []
    for key in selected:
        print(f"Running {key} on {args.model} ({args.base_url})...", flush=True)
        try:
            r = runners[key](args)
        except Exception as e:
            r = {"suite": key, "score": "0/?", "error": str(e)}
        print(f"  -> {r['suite']}: score={r.get('score')} time={r.get('elapsed_s', '-')}s", flush=True)
        results.append(r)

    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    ts = dt.datetime.now().strftime("%Y%m%d_%H%M%S")
    safe_model = re.sub(r"[^a-zA-Z0-9._-]+", "_", args.model)
    out_path = out_dir / f"{safe_model}_{ts}.json"
    out_path.write_text(json.dumps({"model": args.model, "base_url": args.base_url, "disable_thinking": args.disable_thinking, "results": results}, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Saved: {out_path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
