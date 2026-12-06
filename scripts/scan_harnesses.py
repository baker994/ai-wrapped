#!/usr/bin/env python3
"""
AI Wrapped — 100% Local Multi-Harness Log Scanner
Zero third-party dependencies. Strictly read-only. Nothing leaves your machine.

Supports:
  - Antigravity  (~/.gemini/antigravity/brain/*/.system_generated/logs/transcript.jsonl)
  - Claude Code  (~/.claude/projects/*/*.jsonl)
  - Codex CLI    (~/.codex/sessions/**/*.jsonl)
  - Cursor       (workspaceStorage/*/state.vscdb + ~/.cursor/projects/*/*.jsonl)
"""

import argparse
import glob
import json
import os
import platform
import re
import sqlite3
from collections import Counter, defaultdict
from datetime import datetime, timedelta, timezone
from typing import Any, Dict, List, Optional, Tuple


POLITE_RE = re.compile(
    r"\b(thanks|thank you|thx|ty|please|pls|plz|appreciate|great job|awesome|perfect|nice)\b"
    r"|شكرا|شكراً|يعطيك العافية|ممتاز|رائع|لو سمحت",
    re.I,
)
CORRECTION_RE = re.compile(
    r"\b(no[,!.\s]|nope|wait|stop|wrong|don't|dont|instead|fix|actually|not what|change it|redo|revert|remove)\b"
    r"|(^|\s)لا[\s،]|عدل|تعديل|احذف|غلط|خطأ|مشكلة|وقف",
    re.I,
)
SKILL_PATH_RE = re.compile(r"/skills/([^/\"'\s]+)/SKILL\.md")
WS_PATH_RE = re.compile(
    r"/(?:Users|home)/[^/\"'\s]+/(?:Downloads|Documents|Desktop|Projects|Code|dev|src|repos|work)/([^/\"'\s\\]+)"
)


def parse_ts(val: Any) -> Optional[datetime]:
    if val is None:
        return None
    if isinstance(val, (int, float)):
        if val > 1e12:
            val = val / 1000.0
        try:
            return datetime.fromtimestamp(val, tz=timezone.utc)
        except Exception:
            return None
    if isinstance(val, str) and val.strip():
        s = val.strip()
        try:
            return datetime.fromisoformat(s.replace("Z", "+00:00"))
        except Exception:
            return None
    return None


def classify_lang(text: str) -> str:
    ar = len(re.findall(r"[\u0600-\u06FF]", text))
    en = len(re.findall(r"[A-Za-z]", text))
    if ar == 0 and en == 0:
        return "other"
    if ar > 0 and en > 0:
        ratio = ar / (ar + en)
        if 0.15 <= ratio <= 0.85:
            return "mixed"
        return "arabic" if ar > en else "english"
    return "arabic" if ar > 0 else "english"


def normalize_model_name(raw: Optional[str]) -> str:
    """Turn raw API/harness model IDs into crisp, human-readable family names."""
    if not raw or not isinstance(raw, str):
        return "unlabeled"
    ml = raw.strip().lower()
    if not ml or ml == "unknown":
        return "unlabeled"
    if "gemini-4-hydrogen" in ml:
        return "Gemini 4 Hydrogen"
    if "gemini-4-neon" in ml:
        return "Gemini 4 Neon"
    if "gemini-4-carbon" in ml:
        return "Gemini 4 Carbon"
    if "gemini-3.8-flash" in ml:
        return "Gemini 3.8 Flash"
    if "gemini-2.5-pro" in ml:
        return "Gemini 2.5 Pro"
    if "gemini-2.5-flash" in ml:
        return "Gemini 2.5 Flash"
    if "orchestrator" in ml:
        return "Orchestrator"
    if "flash-worker" in ml:
        return "Flash Worker"
    if "opus" in ml:
        m = re.search(r"opus[- ]?(\d+(?:[.-]\d+)?)", ml)
        return f"Claude Opus {m.group(1).replace('-', '.')}" if m else "Claude Opus"
    if "sonnet" in ml:
        m = re.search(r"sonnet[- ]?(\d+(?:[.-]\d+)?)", ml)
        return f"Claude Sonnet {m.group(1).replace('-', '.')}" if m else "Claude Sonnet"
    if "haiku" in ml:
        m = re.search(r"haiku[- ]?(\d+(?:[.-]\d+)?)", ml)
        return f"Claude Haiku {m.group(1).replace('-', '.')}" if m else "Claude Haiku"
    if "fable" in ml:
        m = re.search(r"fable[- ]?(\d+(?:[.-]\d+)?)", ml)
        return f"Claude Fable {m.group(1).replace('-', '.')}" if m else "Claude Fable"
    if ml.startswith("gpt-"):
        cleaned = re.sub(r"-\d{4}-\d{2}-\d{2}$", "", raw.strip())
        return cleaned.upper().replace("CODEX", "Codex").replace("MINI", "mini")
    if re.match(r"^o\d", ml):
        return re.sub(r"-\d{4}-\d{2}-\d{2}$", "", raw.strip())
    return raw.strip()


def anonymize_bucket(folder_name: str, skills: Optional[List[str]] = None) -> str:
    """Map raw workspace/repo names into safe generic task categories."""
    low = (folder_name or "").lower()
    sk_str = " ".join(skills or []).lower()
    if any(k in low or k in sk_str for k in ("reel", "video", "youtube", "media", "audio", "film", "design", "canva", "figma", "blender", "animation", "podcast", "photo")):
        return "media_visuals"
    if any(k in low or k in sk_str for k in ("newsletter", "blog", "article", "writing", "substack", "linkedin", "content", "book", "docs", "essay", "copy")):
        return "writing_publishing"
    if any(k in low or k in sk_str for k in ("sheet", "excel", "data", "finance", "analytics", "sql", "report", "ops", "invoice", "tax", "crm")):
        return "data_ops"
    if any(k in low or k in sk_str for k in ("unknown", "general", "tmp", "scratch", "")):
        if low in ("", "unknown", "tmp", "scratch"):
            return "research_general"
    return "web_app_builds"


def clean_user_text(raw: str) -> str:
    m = re.search(r"<USER_REQUEST>\s*(.*?)\s*</USER_REQUEST>", raw, re.S)
    if m:
        return m.group(1).strip()
    cleaned = re.sub(r"<ADDITIONAL_METADATA>.*?</ADDITIONAL_METADATA>", "", raw, flags=re.S)
    cleaned = re.sub(r"<system-reminder>.*?</system-reminder>", "", cleaned, flags=re.S)
    return cleaned.strip()


def median(vals: List[float]) -> float:
    if not vals:
        return 0.0
    s = sorted(vals)
    n = len(s)
    return float(s[n // 2] if n % 2 else (s[n // 2 - 1] + s[n // 2]) / 2.0)


def longest_streak(date_strs: List[str]) -> Dict[str, Any]:
    if not date_strs:
        return {"days": 0, "start": "", "end": ""}
    days = sorted({datetime.strptime(d, "%Y-%m-%d").date() for d in date_strs})
    best = cur = 1
    best_s = best_e = cur_s = days[0]
    for i in range(1, len(days)):
        if (days[i] - days[i - 1]).days == 1:
            cur += 1
            if cur > best:
                best = cur
                best_s = cur_s
                best_e = days[i]
        else:
            cur = 1
            cur_s = days[i]
    return {"days": best, "start": str(best_s), "end": str(best_e)}


def pick_archetype(stats: Dict[str, Any]) -> str:
    hrs = stats["activity"]["prompts_by_hour"]
    tot_p = max(1, sum(hrs.values()))
    night_pct = sum(hrs.get(f"{h:02d}", 0) for h in (20, 21, 22, 23, 0, 1, 2)) / tot_p
    morning_pct = sum(hrs.get(f"{h:02d}", 0) for h in (5, 6, 7, 8, 9, 10)) / tot_p
    sub_ratio = stats["totals"]["subagent_sessions"] / max(1, stats["totals"]["interactive_sessions"])
    dow = stats["activity"]["prompts_by_dow"]
    weekend_pct = (dow.get("Fri", 0) + dow.get("Sat", 0) + dow.get("Sun", 0)) / max(1, sum(dow.values()))

    if night_pct >= 0.45 and sub_ratio >= 1.5:
        return "night_shift_director"
    if night_pct >= 0.45:
        return "midnight_builder"
    if morning_pct >= 0.35:
        return "early_architect"
    if sub_ratio >= 2.0:
        return "fleet_commander"
    if weekend_pct >= 0.48:
        return "weekend_maker"
    return "daily_operator"


class Aggregator:
    def __init__(self, start_dt: datetime, end_dt: datetime, tz_offset: float, anonymize: bool):
        self.start_dt = start_dt
        self.end_dt = end_dt
        self.tz = timezone(timedelta(hours=tz_offset))
        self.tz_offset = tz_offset
        self.anonymize = anonymize

        self.harnesses_found: Counter = Counter()
        self.harness_tokens: Counter = Counter()
        self.harness_prompts: Counter = Counter()

        self.interactive_sessions = 0
        self.subagent_sessions = 0
        self.prompts = 0
        self.main_turns = 0
        self.sub_turns = 0
        self.main_tools = 0
        self.sub_tools = 0
        self.main_in = 0
        self.main_cache = 0
        self.main_out = 0
        self.sub_in = 0
        self.sub_cache = 0
        self.sub_out = 0
        self.errors = 0

        self.earliest: Optional[datetime] = None
        self.latest: Optional[datetime] = None
        self.active_dates_prompts = set()
        self.active_dates_all = set()
        self.prompts_by_date: Counter = Counter()
        self.prompts_by_hour: Counter = Counter()
        self.prompts_by_dow: Counter = Counter()
        self.tokens_by_date: Counter = Counter()

        self.tool_counts: Counter = Counter()
        self.subagent_types: Counter = Counter()
        self.terminal_cmds = 0
        self.files_edited = 0
        self.files_written = 0
        self.files_read = 0
        self.browser_actions = 0
        self.web_searches = 0
        self.images_generated = 0

        self.prompt_words: List[int] = []
        self.langs: Counter = Counter()
        self.double_dot_prompts = 0
        self.double_dot_total = 0
        self.question_prompts = 0
        self.short_prompts = 0
        self.polite_prompts = 0
        self.correction_prompts = 0

        self.durations_min: List[float] = []
        self.task_buckets = defaultdict(lambda: {"tokens": 0, "prompts": 0, "turns": 0, "sessions": 0})
        self.heaviest_session = {"tokens": 0, "prompts": 0, "turns": 0, "tools": 0}
        self.max_single_prompt_run = {"turns": 0, "tools": 0}
        self.model_turns: Counter = Counter()
        self.model_tokens: Counter = Counter()
        self.model_main_turns: Counter = Counter()
        self.model_sub_turns: Counter = Counter()
        self.model_recent_turns: Counter = Counter()
        self.model_recent_tokens: Counter = Counter()
        self.model_recent_main_turns: Counter = Counter()
        self.model_first_seen: Dict[str, str] = {}
        self.unlabeled_turns = 0
        self.recent_cutoff = datetime(end_dt.year, 11, 1, tzinfo=timezone.utc)
        if (end_dt - start_dt).days <= 45:
            # For short Nov-Dec windows, compare overall vs. the most recent 7 days
            self.recent_cutoff = end_dt - timedelta(days=7)

    def record_model(self, raw_model: Optional[str], tokens: int, ts: Optional[datetime], is_subagent: bool = False) -> None:
        fam = normalize_model_name(raw_model)
        if fam == "unlabeled":
            self.unlabeled_turns += 1
            return
        self.model_turns[fam] += 1
        self.model_tokens[fam] += tokens
        if is_subagent:
            self.model_sub_turns[fam] += 1
        else:
            self.model_main_turns[fam] += 1
        if ts:
            utc_ts = ts.astimezone(timezone.utc)
            ds = utc_ts.strftime("%Y-%m-%d")
            if fam not in self.model_first_seen or ds < self.model_first_seen[fam]:
                self.model_first_seen[fam] = ds
            if utc_ts >= self.recent_cutoff:
                self.model_recent_turns[fam] += 1
                self.model_recent_tokens[fam] += tokens
                if not is_subagent:
                    self.model_recent_main_turns[fam] += 1

    def in_range(self, ts: Optional[datetime]) -> bool:
        if ts is None:
            return False
        utc_ts = ts.astimezone(timezone.utc)
        return self.start_dt <= utc_ts < self.end_dt

    def record_ts(self, ts: Optional[datetime], is_prompt: bool = False) -> None:
        if ts is None:
            return
        local = ts.astimezone(self.tz)
        if self.earliest is None or local < self.earliest:
            self.earliest = local
        if self.latest is None or local > self.latest:
            self.latest = local
        ds = local.strftime("%Y-%m-%d")
        self.active_dates_all.add(ds)
        if is_prompt:
            self.active_dates_prompts.add(ds)
            self.prompts_by_date[ds] += 1
            self.prompts_by_hour[local.hour] += 1
            self.prompts_by_dow[local.strftime("%a")] += 1

    def record_prompt_text(self, text: str) -> None:
        words = text.split()
        wlen = len(words)
        if wlen == 0:
            return
        self.prompt_words.append(wlen)
        self.langs[classify_lang(text)] += 1
        if wlen <= 3:
            self.short_prompts += 1
        dd = len(re.findall(r"(?<!\.)\.\.(?!\.)", text))
        if dd > 0:
            self.double_dot_prompts += 1
            self.double_dot_total += dd
        if "?" in text or "؟" in text:
            self.question_prompts += 1
        if POLITE_RE.search(text):
            self.polite_prompts += 1
        if CORRECTION_RE.search(text):
            self.correction_prompts += 1

    def classify_tool(self, name: str) -> None:
        self.tool_counts[name] += 1
        nl = name.lower()
        if nl in ("run_command", "bash", "shell", "execute_command", "exec_command", "run_terminal_cmd", "shell_command"):
            self.terminal_cmds += 1
        elif nl in ("edit_file", "edit", "multiedit", "str_replace", "replace_file_content", "apply_patch", "search_replace"):
            self.files_edited += 1
        elif nl in ("write_file", "write", "write_to_file", "create_file"):
            self.files_written += 1
        elif nl in ("read_file", "read", "view_file", "cat"):
            self.files_read += 1
        elif "browser" in nl or "webview" in nl or "playwright" in nl:
            self.browser_actions += 1
        elif nl in ("search_web", "websearch", "web_search", "google_search"):
            self.web_searches += 1
        elif "image" in nl and ("gen" in nl or "create" in nl):
            self.images_generated += 1

    def finalize(self, requested_harness: str) -> Dict[str, Any]:
        tot_in = self.main_in + self.sub_in
        tot_cache = self.main_cache + self.sub_cache
        tot_out = self.main_out + self.sub_out
        tot_all = tot_in + tot_cache + tot_out
        cache_rate = round(100.0 * tot_cache / max(1, tot_in + tot_cache), 1) if (tot_in + tot_cache) > 0 else 0.0

        # Auto-pick primary brand theme
        found_list = [h for h, cnt in self.harnesses_found.most_common() if cnt > 0]
        if requested_harness in ("antigravity", "claude", "codex", "cursor"):
            primary_harness = requested_harness
        elif len(found_list) == 1:
            primary_harness = found_list[0]
        elif len(found_list) > 1:
            # If top harness accounts for >= 75% of tokens/sessions, use its brand theme
            top_h = self.harness_tokens.most_common(1)[0][0] if self.harness_tokens else found_list[0]
            top_share = self.harness_tokens[top_h] / max(1, sum(self.harness_tokens.values()))
            primary_harness = top_h if top_share >= 0.75 else "combined"
        else:
            primary_harness = "antigravity"

        cal_days = 0
        if self.earliest and self.latest:
            cal_days = (self.latest.date() - self.earliest.date()).days + 1

        busiest_date = self.prompts_by_date.most_common(1)[0] if self.prompts_by_date else ("", 0)
        peak_hour = max(range(24), key=lambda h: self.prompts_by_hour[h]) if self.prompts_by_hour else 22
        peak_dow = max(["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"], key=lambda d: self.prompts_by_dow[d]) if self.prompts_by_dow else "Fri"

        task_list = []
        tb_tot_tok = max(1, sum(v["tokens"] for v in self.task_buckets.values()))
        tb_tot_p = max(1, sum(v["prompts"] for v in self.task_buckets.values()))
        for key, v in sorted(self.task_buckets.items(), key=lambda kv: kv[1]["tokens"], reverse=True)[:6]:
            task_list.append({
                "key": key,
                "tokens": v["tokens"],
                "token_pct": round(100.0 * v["tokens"] / tb_tot_tok, 1),
                "prompts": v["prompts"],
                "prompt_pct": round(100.0 * v["prompts"] / tb_tot_p, 1),
                "turns": v["turns"],
                "sessions": v["sessions"],
            })

        labeled_turns = sum(self.model_turns.values())
        labeled_tokens = sum(self.model_tokens.values())
        model_list = []
        for mname, mturns in self.model_turns.most_common(6):
            mtok = self.model_tokens[mname]
            model_list.append({
                "name": mname,
                "turns": mturns,
                "turn_pct": round(100.0 * mturns / max(1, labeled_turns), 1),
                "tokens": mtok,
                "token_pct": round(100.0 * mtok / max(1, labeled_tokens), 1),
                "main_turns": self.model_main_turns[mname],
                "subagent_turns": self.model_sub_turns[mname],
                "first_seen": self.model_first_seen.get(mname, ""),
            })
        top_overall = model_list[0]["name"] if model_list else ""
        top_overall_pct = model_list[0]["turn_pct"] if model_list else 0.0
        top_main = self.model_main_turns.most_common(1)[0] if self.model_main_turns else ("", 0)
        top_sub = self.model_sub_turns.most_common(1)[0] if self.model_sub_turns else ("", 0)
        recent_tot_tok = sum(self.model_recent_tokens.values())
        recent_tot_turns = sum(self.model_recent_turns.values())
        top_recent = (
            self.model_recent_tokens.most_common(1)[0][0]
            if self.model_recent_tokens else (top_main[0] or top_overall)
        )
        top_recent_pct = round(
            100.0 * self.model_recent_tokens.get(top_recent, 0) / max(1, recent_tot_tok), 1
        ) if recent_tot_tok else 0.0
        earliest_labeled = min(self.model_first_seen.values()) if self.model_first_seen else ""

        n_analyzed = len(self.prompt_words)
        result = {
            "meta": {
                "schema_version": "1.0",
                "primary_harness": primary_harness,
                "harnesses_detected": found_list,
                "harness_breakdown": {
                    h: {
                        "sessions": self.harnesses_found[h],
                        "prompts": self.harness_prompts[h],
                        "tokens": self.harness_tokens[h],
                    }
                    for h in found_list
                },
                "anonymized": self.anonymize,
                "tz_offset_hours": self.tz_offset,
                "date_start": self.earliest.strftime("%Y-%m-%d") if self.earliest else self.start_dt.strftime("%Y-%m-%d"),
                "date_end": self.latest.strftime("%Y-%m-%d") if self.latest else self.end_dt.strftime("%Y-%m-%d"),
                "calendar_days": cal_days,
                "generated_at": datetime.now(timezone.utc).isoformat(),
            },
            "totals": {
                "interactive_sessions": self.interactive_sessions,
                "subagent_sessions": self.subagent_sessions,
                "total_sessions": self.interactive_sessions + self.subagent_sessions,
                "prompts": self.prompts,
                "agent_turns": self.main_turns + self.sub_turns,
                "main_turns": self.main_turns,
                "subagent_turns": self.sub_turns,
                "tool_calls": self.main_tools + self.sub_tools,
                "main_tool_calls": self.main_tools,
                "subagent_tool_calls": self.sub_tools,
                "errors": self.errors,
                "fresh_input_tokens": tot_in,
                "cache_read_tokens": tot_cache,
                "output_tokens": tot_out,
                "total_tokens": tot_all,
                "non_cached_tokens": tot_in + tot_out,
                "cache_hit_rate_pct": cache_rate,
                "subagent_tokens": self.sub_in + self.sub_cache + self.sub_out,
                "subagent_token_share_pct": round(100.0 * (self.sub_in + self.sub_cache + self.sub_out) / max(1, tot_all), 1),
                "subagent_turn_share_pct": round(100.0 * self.sub_turns / max(1, self.main_turns + self.sub_turns), 1),
                "subagent_tool_share_pct": round(100.0 * self.sub_tools / max(1, self.main_tools + self.sub_tools), 1),
                "estimated_output_words": int(tot_out * 0.75),
                "user_words_typed": sum(self.prompt_words),
            },
            "actions": {
                "terminal_commands": self.terminal_cmds,
                "files_edited": self.files_edited,
                "files_written": self.files_written,
                "files_read": self.files_read,
                "browser_actions": self.browser_actions,
                "web_searches": self.web_searches,
                "images_generated": self.images_generated,
                "top_tools": self.tool_counts.most_common(12),
                "subagent_types": self.subagent_types.most_common(8),
            },
            "activity": {
                "active_days": len(self.active_dates_prompts) or len(self.active_dates_all),
                "active_days_with_background": len(self.active_dates_all),
                "longest_streak": longest_streak(list(self.active_dates_prompts or self.active_dates_all)),
                "peak_hour": peak_hour,
                "peak_hour_prompts": self.prompts_by_hour[peak_hour],
                "peak_dow": peak_dow,
                "busiest_date": busiest_date[0],
                "busiest_date_prompts": busiest_date[1],
                "prompts_by_hour": {f"{h:02d}": self.prompts_by_hour[h] for h in range(24)},
                "prompts_by_dow": {d: self.prompts_by_dow[d] for d in ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]},
                "median_session_min": round(median(self.durations_min), 1),
            },
            "prompt_style": {
                "analyzed_prompts": n_analyzed,
                "median_words": round(median([float(w) for w in self.prompt_words]), 1),
                "avg_words": round(sum(self.prompt_words) / max(1, n_analyzed), 1),
                "max_words": max(self.prompt_words) if self.prompt_words else 0,
                "short_prompts_le3": self.short_prompts,
                "languages": {
                    "english": self.langs.get("english", 0),
                    "arabic": self.langs.get("arabic", 0),
                    "mixed": self.langs.get("mixed", 0),
                    "other": self.langs.get("other", 0),
                },
                "double_dot_prompts": self.double_dot_prompts,
                "double_dot_total": self.double_dot_total,
                "double_dot_pct": round(100.0 * self.double_dot_prompts / max(1, n_analyzed), 1),
                "question_prompts": self.question_prompts,
                "polite_prompts": self.polite_prompts,
                "polite_pct": round(100.0 * self.polite_prompts / max(1, n_analyzed), 1),
                "correction_prompts": self.correction_prompts,
                "correction_pct": round(100.0 * self.correction_prompts / max(1, n_analyzed), 1),
            },
            "tasks": task_list,
            "models": {
                "labeled_turns": labeled_turns,
                "unlabeled_turns": self.unlabeled_turns,
                "labeled_since": earliest_labeled,
                "top_overall": {"name": top_overall, "turn_pct": top_overall_pct, "tokens": self.model_tokens.get(top_overall, 0)},
                "recent_window_start": self.recent_cutoff.strftime("%Y-%m-%d"),
                "top_recent": {
                    "name": top_recent,
                    "token_pct": top_recent_pct,
                    "tokens": self.model_recent_tokens.get(top_recent, 0),
                    "turns": self.model_recent_turns.get(top_recent, 0),
                    "recent_total_turns": recent_tot_turns,
                },
                "top_main_chat": {
                    "name": top_main[0],
                    "turns": top_main[1],
                    "pct": round(100.0 * top_main[1] / max(1, sum(self.model_main_turns.values())), 1),
                },
                "top_subagent": {
                    "name": top_sub[0],
                    "turns": top_sub[1],
                    "pct": round(100.0 * top_sub[1] / max(1, sum(self.model_sub_turns.values())), 1),
                },
                "breakdown": model_list,
            },
            "outliers": {
                "heaviest_session": self.heaviest_session,
                "max_single_prompt_run": self.max_single_prompt_run,
            },
        }
        result["archetype"] = pick_archetype(result)
        return result


def scan_antigravity(agg: Aggregator) -> int:
    root = os.path.expanduser("~/.gemini/antigravity/brain")
    if not os.path.isdir(root):
        return 0
    current_id = os.environ.get("ANTIGRAVITY_CONVERSATION_ID", "")
    found = 0
    for tpath in sorted(glob.glob(os.path.join(root, "*", ".system_generated", "logs", "transcript.jsonl"))):
        cid = os.path.basename(os.path.dirname(os.path.dirname(os.path.dirname(tpath))))
        if current_id and cid == current_id:
            continue
        c_prompts = 0
        c_turns = 0
        c_tools = 0
        c_in = c_cache = c_out = c_err = 0
        ws_hints: Counter = Counter()
        skills = set()
        user_events: List[Tuple[Optional[datetime], str]] = []
        model_events: List[Tuple[Optional[str], int, Optional[datetime]]] = []
        has_in_range = False
        try:
            with open(tpath, encoding="utf-8", errors="replace") as fh:
                for line in fh:
                    if not line.strip():
                        continue
                    try:
                        ev = json.loads(line)
                    except Exception:
                        continue
                    ts = parse_ts(ev.get("created_at"))
                    if ts and not agg.in_range(ts):
                        continue
                    has_in_range = True
                    agg.record_ts(ts, is_prompt=False)
                    et = ev.get("type")
                    if et == "USER_INPUT" and ev.get("source") == "USER_EXPLICIT":
                        raw = ev.get("content", "")
                        if isinstance(raw, str):
                            for w in WS_PATH_RE.findall(raw):
                                ws_hints[w.rstrip("\\")] += 1
                            user_events.append((ts, clean_user_text(raw)))
                        c_prompts += 1
                    elif et == "PLANNER_RESPONSE":
                        c_turns += 1
                        it = int(ev.get("input_tokens") or 0)
                        ct = int(ev.get("cache_read_tokens") or 0)
                        ot = int(ev.get("output_tokens") or 0)
                        c_in += it
                        c_cache += ct
                        c_out += ot
                        model_events.append((ev.get("model"), it + ct + ot, ts))
                        for tc in (ev.get("tool_calls") or []):
                            c_tools += 1
                            tname = tc.get("name") or "unknown"
                            agg.classify_tool(tname)
                            args = tc.get("args") or {}
                            astr = json.dumps(args, ensure_ascii=False)
                            for w in WS_PATH_RE.findall(astr):
                                ws_hints[w.rstrip("\\")] += 1
                            if tname == "read_file":
                                for sk in SKILL_PATH_RE.findall(astr):
                                    skills.add(sk)
                            elif tname == "invoke_subagent":
                                st = str(args.get("TypeName") or "agent").strip('"')
                                agg.subagent_types[st] += 1
                    elif et == "ERROR_MESSAGE":
                        c_err += 1
        except Exception:
            continue

        if not has_in_range:
            continue
        found += 1
        is_sub = c_prompts == 0
        for rm, rtok, rts in model_events:
            agg.record_model(rm, rtok, rts, is_subagent=is_sub)
        agg.harnesses_found["antigravity"] += 1
        agg.harness_tokens["antigravity"] += (c_in + c_cache + c_out)
        agg.harness_prompts["antigravity"] += c_prompts
        agg.errors += c_err
        if is_sub:
            agg.subagent_sessions += 1
            agg.sub_turns += c_turns
            agg.sub_tools += c_tools
            agg.sub_in += c_in
            agg.sub_cache += c_cache
            agg.sub_out += c_out
        else:
            agg.interactive_sessions += 1
            agg.prompts += c_prompts
            agg.main_turns += c_turns
            agg.main_tools += c_tools
            agg.main_in += c_in
            agg.main_cache += c_cache
            agg.main_out += c_out
            ts_list = [u[0] for u in user_events if u[0] is not None]
            if len(ts_list) >= 2:
                dur = (max(ts_list) - min(ts_list)).total_seconds() / 60.0
                if 0 < dur <= 720:
                    agg.durations_min.append(dur)
            for uts, utxt in user_events:
                agg.record_ts(uts, is_prompt=True)
                agg.record_prompt_text(utxt)
            if c_prompts == 1 and c_turns > agg.max_single_prompt_run["turns"]:
                agg.max_single_prompt_run = {"turns": c_turns, "tools": c_tools}

        sess_tok = c_in + c_cache + c_out
        if sess_tok > agg.heaviest_session["tokens"] and not is_sub:
            agg.heaviest_session = {"tokens": sess_tok, "prompts": c_prompts, "turns": c_turns, "tools": c_tools}

        top_ws = ws_hints.most_common(1)[0][0] if ws_hints else "unknown"
        bkey = anonymize_bucket(top_ws, list(skills)) if agg.anonymize else top_ws
        b = agg.task_buckets[bkey]
        b["tokens"] += sess_tok
        b["prompts"] += c_prompts
        b["turns"] += c_turns
        b["sessions"] += 1
    return found


def scan_claude_code(agg: Aggregator) -> int:
    root = os.path.expanduser("~/.claude/projects")
    if not os.path.isdir(root):
        return 0
    found = 0
    for jpath in sorted(glob.glob(os.path.join(root, "*", "*.jsonl"))):
        base = os.path.basename(jpath)
        proj = os.path.basename(os.path.dirname(jpath))
        is_sub_file = base.startswith("agent-")
        c_prompts = c_turns = c_tools = 0
        c_in = c_cache = c_out = 0
        has_in_range = False
        user_events: List[Tuple[Optional[datetime], str]] = []
        model_events: List[Tuple[Optional[str], int, Optional[datetime]]] = []
        try:
            with open(jpath, encoding="utf-8", errors="replace") as fh:
                for line in fh:
                    if not line.strip():
                        continue
                    try:
                        ev = json.loads(line)
                    except Exception:
                        continue
                    ts = parse_ts(ev.get("timestamp"))
                    if ts and not agg.in_range(ts):
                        continue
                    has_in_range = True
                    agg.record_ts(ts, is_prompt=False)
                    if ev.get("isSidechain"):
                        is_sub_file = True
                    etype = ev.get("type")
                    msg = ev.get("message") or {}
                    if etype == "user" and not ev.get("isMeta"):
                        content = msg.get("content", "")
                        if isinstance(content, str) and content.strip():
                            c_prompts += 1
                            user_events.append((ts, clean_user_text(content)))
                        elif isinstance(content, list):
                            texts = [
                                blk.get("text", "")
                                for blk in content
                                if isinstance(blk, dict) and blk.get("type") == "text"
                            ]
                            joined = " ".join(texts).strip()
                            if joined:
                                c_prompts += 1
                                user_events.append((ts, clean_user_text(joined)))
                    elif etype == "assistant":
                        c_turns += 1
                        usage = msg.get("usage") or {}
                        ti = int(usage.get("input_tokens") or 0) + int(usage.get("cache_creation_input_tokens") or 0)
                        tc = int(usage.get("cache_read_input_tokens") or 0)
                        to = int(usage.get("output_tokens") or 0)
                        c_in += ti
                        c_cache += tc
                        c_out += to
                        model_events.append((msg.get("model"), ti + tc + to, ts))
                        content = msg.get("content") or []
                        if isinstance(content, list):
                            for blk in content:
                                if isinstance(blk, dict) and blk.get("type") == "tool_use":
                                    c_tools += 1
                                    tname = blk.get("name") or "unknown"
                                    agg.classify_tool(tname)
                                    if tname in ("Task", "Agent"):
                                        inp = blk.get("input") or {}
                                        agg.subagent_types[str(inp.get("subagent_type") or "agent")] += 1
        except Exception:
            continue

        if not has_in_range:
            continue
        found += 1
        is_sub = is_sub_file or c_prompts == 0
        for rm, rtok, rts in model_events:
            agg.record_model(rm, rtok, rts, is_subagent=is_sub)
        agg.harnesses_found["claude"] += 1
        agg.harness_tokens["claude"] += (c_in + c_cache + c_out)
        agg.harness_prompts["claude"] += (0 if is_sub else c_prompts)
        if is_sub:
            agg.subagent_sessions += 1
            agg.sub_turns += c_turns
            agg.sub_tools += c_tools
            agg.sub_in += c_in
            agg.sub_cache += c_cache
            agg.sub_out += c_out
        else:
            agg.interactive_sessions += 1
            agg.prompts += c_prompts
            agg.main_turns += c_turns
            agg.main_tools += c_tools
            agg.main_in += c_in
            agg.main_cache += c_cache
            agg.main_out += c_out
            ts_list = [u[0] for u in user_events if u[0] is not None]
            if len(ts_list) >= 2:
                dur = (max(ts_list) - min(ts_list)).total_seconds() / 60.0
                if 0 < dur <= 720:
                    agg.durations_min.append(dur)
            for uts, utxt in user_events:
                agg.record_ts(uts, is_prompt=True)
                agg.record_prompt_text(utxt)
            if c_prompts == 1 and c_turns > agg.max_single_prompt_run["turns"]:
                agg.max_single_prompt_run = {"turns": c_turns, "tools": c_tools}

        sess_tok = c_in + c_cache + c_out
        if sess_tok > agg.heaviest_session["tokens"] and not is_sub:
            agg.heaviest_session = {"tokens": sess_tok, "prompts": c_prompts, "turns": c_turns, "tools": c_tools}
        proj_clean = proj.split("-")[-1] if "-" in proj else proj
        bkey = anonymize_bucket(proj_clean) if agg.anonymize else proj_clean
        b = agg.task_buckets[bkey]
        b["tokens"] += sess_tok
        b["prompts"] += (0 if is_sub else c_prompts)
        b["turns"] += c_turns
        b["sessions"] += 1
    return found


def scan_codex(agg: Aggregator) -> int:
    root = os.path.expanduser("~/.codex/sessions")
    if not os.path.isdir(root):
        return 0
    found = 0
    for jpath in sorted(glob.glob(os.path.join(root, "**", "*.jsonl"), recursive=True)):
        c_prompts = c_turns = c_tools = 0
        c_in = c_cache = c_out = 0
        last_totals = (0, 0, 0)
        has_in_range = False
        cwd_hint = "unknown"
        sess_model = None
        last_ts = None
        user_events: List[Tuple[Optional[datetime], str]] = []
        try:
            with open(jpath, encoding="utf-8", errors="replace") as fh:
                for line in fh:
                    if not line.strip():
                        continue
                    try:
                        ev = json.loads(line)
                    except Exception:
                        continue
                    ts = parse_ts(ev.get("timestamp"))
                    if ts and not agg.in_range(ts):
                        continue
                    has_in_range = True
                    agg.record_ts(ts, is_prompt=False)
                    if ts:
                        last_ts = ts
                    etype = ev.get("type")
                    payload = ev.get("payload") or {}
                    if etype == "session_meta":
                        cwd = payload.get("cwd") or ""
                        if cwd:
                            cwd_hint = os.path.basename(cwd.rstrip("/")) or "unknown"
                        if payload.get("model"):
                            sess_model = payload.get("model")
                    elif etype == "turn_context" and payload.get("model"):
                        sess_model = payload.get("model")
                    elif etype == "response_item":
                        ptype = payload.get("type")
                        role = payload.get("role")
                        if ptype == "message" and role == "user":
                            parts = payload.get("content") or []
                            txt = " ".join(p.get("text", "") for p in parts if isinstance(p, dict)).strip()
                            if txt:
                                c_prompts += 1
                                user_events.append((ts, clean_user_text(txt)))
                        elif ptype == "message" and role == "assistant":
                            c_turns += 1
                        elif ptype in ("function_call", "custom_tool_call"):
                            c_tools += 1
                            agg.classify_tool(payload.get("name") or "tool")
                    elif etype == "event_msg" and payload.get("type") == "token_count":
                        info = payload.get("info") or {}
                        tu = info.get("total_token_usage") or {}
                        if tu:
                            tin = int(tu.get("input_tokens") or 0)
                            tcache = int(tu.get("cached_input_tokens") or 0)
                            tout = int(tu.get("output_tokens") or 0)
                            last_totals = (max(0, tin - tcache), tcache, tout)
        except Exception:
            continue
        if not has_in_range:
            continue
        c_in, c_cache, c_out = last_totals
        if sess_model:
            agg.record_model(sess_model, c_in + c_cache + c_out, last_ts, is_subagent=False)
        found += 1
        agg.harnesses_found["codex"] += 1
        agg.harness_tokens["codex"] += (c_in + c_cache + c_out)
        agg.harness_prompts["codex"] += c_prompts
        agg.interactive_sessions += 1
        agg.prompts += c_prompts
        agg.main_turns += max(c_turns, c_tools // 2)
        agg.main_tools += c_tools
        agg.main_in += c_in
        agg.main_cache += c_cache
        agg.main_out += c_out
        for uts, utxt in user_events:
            agg.record_ts(uts, is_prompt=True)
            agg.record_prompt_text(utxt)
        bkey = anonymize_bucket(cwd_hint) if agg.anonymize else cwd_hint
        b = agg.task_buckets[bkey]
        b["tokens"] += (c_in + c_cache + c_out)
        b["prompts"] += c_prompts
        b["turns"] += c_turns
        b["sessions"] += 1
    return found


def scan_cursor(agg: Aggregator) -> int:
    sys_name = platform.system()
    roots = []
    if sys_name == "Darwin":
        roots.append(os.path.expanduser("~/Library/Application Support/Cursor/User/workspaceStorage"))
    elif sys_name == "Linux":
        roots.append(os.path.expanduser("~/.config/Cursor/User/workspaceStorage"))
    elif sys_name == "Windows":
        appdata = os.environ.get("APPDATA", "")
        if appdata:
            roots.append(os.path.join(appdata, "Cursor", "User", "workspaceStorage"))

    found = 0
    for r in roots:
        if not os.path.isdir(r):
            continue
        for db_path in sorted(glob.glob(os.path.join(r, "*", "state.vscdb"))):
            try:
                conn = sqlite3.connect(f"file:{db_path}?mode=ro", uri=True)
                cur = conn.cursor()
                rows = cur.execute(
                    "SELECT key, value FROM ItemTable WHERE key IN "
                    "('composer.composerData', 'workbench.panel.aichat.view.aichat.chatdata')"
                ).fetchall()
                conn.close()
            except Exception:
                continue
            for key, raw in rows:
                try:
                    data = json.loads(raw)
                except Exception:
                    continue
                items = data.get("allComposers") or data.get("tabs") or []
                for item in items:
                    ts = parse_ts(item.get("createdAt") or item.get("lastUpdatedAt") or item.get("timestamp"))
                    if ts and not agg.in_range(ts):
                        continue
                    found += 1
                    agg.harnesses_found["cursor"] += 1
                    agg.interactive_sessions += 1
                    agg.record_ts(ts, is_prompt=False)
                    bubbles = item.get("conversation") or item.get("bubbles") or []
                    c_p = c_t = 0
                    for b in bubbles:
                        if not isinstance(b, dict):
                            continue
                        btype = b.get("type")
                        btxt = b.get("text") or b.get("rawText") or ""
                        if btype in (1, "user"):
                            c_p += 1
                            agg.record_ts(ts, is_prompt=True)
                            if isinstance(btxt, str):
                                agg.record_prompt_text(btxt)
                        elif btype in (2, "ai", "assistant"):
                            c_t += 1
                    agg.prompts += c_p
                    agg.harness_prompts["cursor"] += c_p
                    agg.main_turns += c_t
                    bkey = "web_app_builds" if agg.anonymize else "cursor"
                    agg.task_buckets[bkey]["prompts"] += c_p
                    agg.task_buckets[bkey]["turns"] += c_t
                    agg.task_buckets[bkey]["sessions"] += 1
    return found


def build_demo_data(harness: str) -> Dict[str, Any]:
    """Generate realistic anonymized demo stats for previewing any brand theme."""
    h = harness.lower()
    return {
        "meta": {
            "schema_version": "1.0",
            "primary_harness": h,
            "harnesses_detected": [h],
            "harness_breakdown": {h: {"sessions": 194, "prompts": 1240, "tokens": 982_400_000}},
            "anonymized": True,
            "tz_offset_hours": 0,
            "date_start": "2026-01-12",
            "date_end": "2026-12-06",
            "calendar_days": 329,
            "generated_at": "2026-12-06T12:00:00+00:00",
        },
        "totals": {
            "interactive_sessions": 112,
            "subagent_sessions": 82,
            "total_sessions": 194,
            "prompts": 1240,
            "agent_turns": 8640,
            "main_turns": 5420,
            "subagent_turns": 3220,
            "tool_calls": 14890,
            "main_tool_calls": 9610,
            "subagent_tool_calls": 5280,
            "errors": 198,
            "fresh_input_tokens": 118_600_000,
            "cache_read_tokens": 852_100_000,
            "output_tokens": 11_700_000,
            "total_tokens": 982_400_000,
            "non_cached_tokens": 130_300_000,
            "cache_hit_rate_pct": 87.8,
            "subagent_tokens": 284_900_000,
            "subagent_token_share_pct": 29.0,
            "subagent_turn_share_pct": 37.3,
            "subagent_tool_share_pct": 35.5,
            "estimated_output_words": 8_775_000,
            "user_words_typed": 41_200,
        },
        "actions": {
            "terminal_commands": 2840,
            "files_edited": 2190,
            "files_written": 740,
            "files_read": 5920,
            "browser_actions": 640,
            "web_searches": 510,
            "images_generated": 48,
            "top_tools": [["read_file", 5920], ["run_command", 2840], ["edit_file", 2190], ["write_file", 740]],
            "subagent_types": [["research", 46], ["browser", 24], ["worker", 12]],
        },
        "activity": {
            "active_days": 186,
            "active_days_with_background": 192,
            "longest_streak": {"days": 19, "start": "2026-10-04", "end": "2026-10-22"},
            "peak_hour": 21,
            "peak_hour_prompts": 154,
            "peak_dow": "Thu",
            "busiest_date": "2026-11-19",
            "busiest_date_prompts": 64,
            "prompts_by_hour": {
                "00": 42, "01": 14, "02": 0, "03": 0, "04": 0, "05": 0,
                "06": 6, "07": 18, "08": 34, "09": 58, "10": 72, "11": 64,
                "12": 40, "13": 52, "14": 68, "15": 79, "16": 62, "17": 48,
                "18": 74, "19": 96, "20": 118, "21": 154, "22": 92, "23": 49,
            },
            "prompts_by_dow": {"Mon": 172, "Tue": 194, "Wed": 186, "Thu": 228, "Fri": 168, "Sat": 162, "Sun": 130},
            "median_session_min": 64.0,
        },
        "prompt_style": {
            "analyzed_prompts": 1240,
            "median_words": 24,
            "avg_words": 33.2,
            "max_words": 510,
            "short_prompts_le3": 98,
            "languages": {"english": 1120, "arabic": 82, "mixed": 38, "other": 0},
            "double_dot_prompts": 186,
            "double_dot_total": 312,
            "double_dot_pct": 15.0,
            "question_prompts": 348,
            "polite_prompts": 124,
            "polite_pct": 10.0,
            "correction_prompts": 322,
            "correction_pct": 26.0,
        },
        "tasks": [
            {"key": "web_app_builds", "tokens": 471_500_000, "token_pct": 48.0, "prompts": 540, "prompt_pct": 43.5, "turns": 4120, "sessions": 68},
            {"key": "research_general", "tokens": 235_800_000, "token_pct": 24.0, "prompts": 290, "prompt_pct": 23.4, "turns": 2180, "sessions": 52},
            {"key": "data_ops", "tokens": 167_000_000, "token_pct": 17.0, "prompts": 210, "prompt_pct": 16.9, "turns": 1410, "sessions": 39},
            {"key": "writing_publishing", "tokens": 108_100_000, "token_pct": 11.0, "prompts": 200, "prompt_pct": 16.1, "turns": 930, "sessions": 35},
        ],
        "models": {
            "labeled_turns": 8640,
            "unlabeled_turns": 0,
            "labeled_since": "2026-01-12",
            "top_overall": {
                "name": {"claude": "Claude Sonnet 4.5", "codex": "GPT-5.2 Codex", "cursor": "Claude Sonnet 4.5"}.get(h, "Gemini 4 Hydrogen"),
                "turn_pct": 58.4,
                "tokens": 573_700_000,
            },
            "recent_window_start": "2026-11-01",
            "top_recent": {
                "name": {"claude": "Claude Opus 5.5", "codex": "GPT-5.3 Codex", "cursor": "Gemini 4 Neon"}.get(h, "Gemini 4 Neon"),
                "token_pct": 54.2,
                "tokens": 148_200_000,
                "turns": 1120,
                "recent_total_turns": 2060,
            },
            "top_main_chat": {
                "name": {"claude": "Claude Opus 5.5", "codex": "GPT-5.3 Codex", "cursor": "Gemini 4 Neon"}.get(h, "Gemini 4 Neon"),
                "turns": 3120,
                "pct": 57.6,
            },
            "top_subagent": {
                "name": {"claude": "Claude Haiku 4.5", "codex": "GPT-5.2 mini", "cursor": "Gemini 4 Hydrogen"}.get(h, "Gemini 4 Hydrogen"),
                "turns": 2380,
                "pct": 73.9,
            },
            "breakdown": [
                {"name": {"claude": "Claude Sonnet 4.5", "codex": "GPT-5.2 Codex", "cursor": "Claude Sonnet 4.5"}.get(h, "Gemini 4 Hydrogen"), "turns": 5045, "turn_pct": 58.4, "tokens": 573_700_000, "token_pct": 58.4, "main_turns": 1840, "subagent_turns": 3205, "first_seen": "2026-01-12"},
                {"name": {"claude": "Claude Opus 5.5", "codex": "GPT-5.3 Codex", "cursor": "Gemini 4 Neon"}.get(h, "Gemini 4 Neon"), "turns": 2480, "turn_pct": 28.7, "tokens": 314_400_000, "token_pct": 32.0, "main_turns": 2120, "subagent_turns": 360, "first_seen": "2026-11-02"},
                {"name": {"claude": "Claude Haiku 4.5", "codex": "GPT-5.2 mini", "cursor": "GPT-5.2 Codex"}.get(h, "Gemini 4 Carbon"), "turns": 1115, "turn_pct": 12.9, "tokens": 94_300_000, "token_pct": 9.6, "main_turns": 420, "subagent_turns": 695, "first_seen": "2026-03-14"},
            ],
        },
        "outliers": {
            "heaviest_session": {"tokens": 94_200_000, "prompts": 62, "turns": 618, "tools": 1120},
            "max_single_prompt_run": {"turns": 114, "tools": 96},
        },
        "archetype": "midnight_builder",
    }


def main() -> None:
    p = argparse.ArgumentParser(description="100% local multi-harness AI Wrapped scanner")
    p.add_argument("--harness", default="auto", choices=["auto", "all", "antigravity", "claude", "codex", "cursor"])
    p.add_argument("--since", default="2026-01-01", help="Start date inclusive (YYYY-MM-DD)")
    p.add_argument("--until", default="2026-12-31", help="End date inclusive (YYYY-MM-DD)")
    p.add_argument("--tz-offset", type=float, default=0.0, help="Local timezone offset from UTC in hours")
    p.add_argument("--show-projects", action="store_true", help="Keep raw folder names instead of generic task buckets")
    p.add_argument("--demo", choices=["antigravity", "claude", "codex", "cursor"], help="Emit demo JSON for theme preview")
    p.add_argument("--out", default="./wrapped-output/wrapped_data.json", help="Output JSON path")
    args = p.parse_args()

    os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
    if args.demo:
        data = build_demo_data(args.demo)
        with open(args.out, "w", encoding="utf-8") as fh:
            json.dump(data, fh, ensure_ascii=False, indent=2)
        print(f"Wrote demo data for '{args.demo}' -> {args.out}")
        return

    start_dt = datetime.strptime(args.since, "%Y-%m-%d").replace(tzinfo=timezone.utc)
    end_dt = datetime.strptime(args.until, "%Y-%m-%d").replace(tzinfo=timezone.utc) + timedelta(days=1)
    agg = Aggregator(start_dt, end_dt, args.tz_offset, anonymize=not args.show_projects)

    targets = ["antigravity", "claude", "codex", "cursor"] if args.harness in ("auto", "all") else [args.harness]
    scanners = {
        "antigravity": scan_antigravity,
        "claude": scan_claude_code,
        "codex": scan_codex,
        "cursor": scan_cursor,
    }
    for t in targets:
        n = scanners[t](agg)
        print(f"  [{t}] sessions in range: {n}")

    data = agg.finalize(args.harness)
    with open(args.out, "w", encoding="utf-8") as fh:
        json.dump(data, fh, ensure_ascii=False, indent=2)
    print(f"Saved wrapped data -> {args.out} (primary theme: {data['meta']['primary_harness']})")


if __name__ == "__main__":
    main()
