#!/usr/bin/env python3
"""Periodic health check for the MD Nexa Arcade Hub leaderboard API.

The workflow .github/workflows/leaderboard-health.yml runs this script every
15 minutes. It checks the two public calls that the weekly leaderboard page
needs, records the timings, and exits with:

    0  ok    both calls pass and both are under the slow limits
    2  slow  both calls pass, but health or week is over the slow limit
    1  down  timeout, network error, HTTP != 200, bad JSON, ok != true,
             missing players list, or missing/wrong CORS header

Nothing is written to the game API. Results go to the health-log branch:
leaderboard-health.jsonl (one line per check), summary.json and README.md.
"""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import tempfile
import time
from datetime import datetime, timezone
from typing import Any

API = os.environ.get("HEALTH_API", "https://md-nexa-arcade-hub-cyd50b.freebuff.site").rstrip("/")
ORIGIN = os.environ.get("HEALTH_ORIGIN", "https://mdnexa.online")
SLOW_HEALTH_MS = int(os.environ.get("HEALTH_SLOW_MS", "2500"))
SLOW_WEEK_MS = int(os.environ.get("HEALTH_SLOW_MS_WEEK", "4000"))
TIMEOUT_S = int(os.environ.get("HEALTH_TIMEOUT_S", "12"))
KEEP_DAYS = int(os.environ.get("HEALTH_KEEP_DAYS", "60"))
MAX_ENTRIES = 20000
CURL_FMT = (
    "%{http_code} %{time_namelookup} %{time_connect} %{time_appconnect} "
    "%{time_starttransfer} %{time_total} %{size_download}"
)
EXIT_OK, EXIT_DOWN, EXIT_SLOW = 0, 1, 2


def _ms(seconds: Any) -> int:
    try:
        return int(round(float(seconds) * 1000))
    except (TypeError, ValueError):
        return 0


def _iso_now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def write_text(path: str, text: str) -> None:
    folder = os.path.dirname(os.path.abspath(path))
    os.makedirs(folder, exist_ok=True)
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(text)
    os.replace(tmp, path)


def run_probe(url: str) -> tuple[dict[str, Any], dict[str, Any] | None]:
    """Call one URL with curl, keep the timings, the CORS header and the JSON body."""
    started = time.monotonic()
    with tempfile.TemporaryDirectory(prefix="lb-health-") as tmp:
        body_path = os.path.join(tmp, "body")
        head_path = os.path.join(tmp, "headers")
        cmd = [
            "curl", "-sS", "-L",
            "--connect-timeout", str(min(5, TIMEOUT_S)),
            "--max-time", str(TIMEOUT_S),
            "-o", body_path, "-D", head_path,
            "-w", CURL_FMT,
            "-H", f"Origin: {ORIGIN}",
            "-H", "Cache-Control: no-cache",
            "-H", "Accept: application/json",
            url,
        ]
        proc = subprocess.run(cmd, capture_output=True, text=True)
        elapsed_ms = _ms(time.monotonic() - started)
        out: dict[str, Any] = {
            "ok": False, "http": 0, "timings_ms": {}, "elapsed_ms": elapsed_ms,
            "cors": "", "bytes": 0, "error": "",
        }
        if proc.returncode != 0:
            err = " ".join((proc.stderr or "").split())[:240]
            out["error"] = f"curl exit {proc.returncode}" + (f": {err}" if err else "")
            return out, None
        parts = proc.stdout.strip().split()
        if len(parts) != 7 or not parts[0].isdigit():
            out["error"] = "could not read curl timings"
            return out, None
        http_code, dns, conn, tls, ttfb, total, size = parts
        out["http"] = int(http_code)
        out["timings_ms"] = {
            "dns": _ms(dns),
            "connect": _ms(conn),
            "tls": _ms(tls),
            "ttfb": _ms(ttfb),
            "total": max(1, _ms(total)),
        }
        try:
            out["bytes"] = int(float(size))
        except ValueError:
            out["bytes"] = 0
        cors = ""
        try:
            with open(head_path, "r", encoding="latin-1") as fh:
                for line in fh:
                    if line.lower().startswith("access-control-allow-origin:"):
                        cors = line.split(":", 1)[1].strip()
        except OSError:
            pass
        out["cors"] = cors
        try:
            with open(body_path, "rb") as fh:
                raw = fh.read(500000)
            body = json.loads(raw.decode("utf-8", "replace"))
        except Exception as exc:  # bad JSON, empty body, read error
            out["error"] = f"bad JSON ({type(exc).__name__})"
            return out, None
        return out, body if isinstance(body, dict) else None


def _cors_ok(probe: dict[str, Any]) -> bool:
    return probe.get("cors", "") in (ORIGIN, "*")


def check_health(now_ms: int) -> tuple[dict[str, Any], list[str], list[str]]:
    url = f"{API}/api/health?x={now_ms}"
    r, body = run_probe(url)
    r["url"] = url
    problems: list[str] = []
    slows: list[str] = []
    if r["http"] == 0:
        problems.append("health: " + (r["error"] or "no response"))
    else:
        if r["http"] != 200:
            problems.append(f"health: HTTP {r['http']}")
        if body is None:
            problems.append("health: " + (r["error"] or "invalid JSON"))
        else:
            if body.get("ok") is not True:
                problems.append(f"health: ok={body.get('ok')!r} error={body.get('error', '')!r}")
            for key in ("version", "runs", "reviews", "votes"):
                r[key] = body.get(key)
            r["backup"] = body.get("backup")
            backup_at = body.get("backupAt")
            if isinstance(backup_at, (int, float)) and backup_at > 0:
                r["backup_age_min"] = int(max(0, (now_ms - backup_at) // 60000))
        if not _cors_ok(r):
            problems.append(f"health: CORS header {r['cors'] or 'missing'!r} (browser cannot read it)")
        total = int((r.get("timings_ms") or {}).get("total") or 0)
        if not problems and total > SLOW_HEALTH_MS:
            slows.append(f"health slow: {total} ms > {SLOW_HEALTH_MS} ms")
    r["ok"] = not problems
    return r, problems, slows


def check_week(now_ms: int) -> tuple[dict[str, Any], list[str], list[str]]:
    url = f"{API}/api/week?limit=50&days=7&x={now_ms}"
    r, body = run_probe(url)
    r["url"] = url
    problems: list[str] = []
    slows: list[str] = []
    if r["http"] == 0:
        problems.append("week: " + (r["error"] or "no response"))
    else:
        if r["http"] != 200:
            problems.append(f"week: HTTP {r['http']}")
        if body is None:
            problems.append("week: " + (r["error"] or "invalid JSON"))
        else:
            if body.get("ok") is not True:
                problems.append(f"week: ok={body.get('ok')!r} error={body.get('error', '')!r}")
            players = body.get("players")
            if not isinstance(players, list):
                problems.append("week: players is not a list")
            else:
                r["players"] = len(players)
                counts: dict[str, int] = {}
                for p in players:
                    if not isinstance(p, dict):
                        continue
                    nm = str(p.get("name", "")).strip().lower()
                    if nm:
                        counts[nm] = counts.get(nm, 0) + 1
                r["duplicate_names"] = sorted(k for k, v in counts.items() if v > 1)
        if not _cors_ok(r):
            problems.append(f"week: CORS header {r['cors'] or 'missing'!r} (browser cannot read it)")
        total = int((r.get("timings_ms") or {}).get("total") or 0)
        if not problems and total > SLOW_WEEK_MS:
            slows.append(f"week slow: {total} ms > {SLOW_WEEK_MS} ms")
    r["ok"] = not problems
    return r, problems, slows


def build_entry() -> dict[str, Any]:
    now_dt = datetime.now(timezone.utc)
    now_ms = int(now_dt.timestamp() * 1000)
    stamp = now_dt.strftime("%Y-%m-%dT%H:%M:%SZ")
    health, h_problems, h_slows = check_health(now_ms)
    week, w_problems, w_slows = check_week(now_ms)
    problems = h_problems + w_problems
    slows = h_slows + w_slows
    status = "down" if problems else ("slow" if slows else "ok")
    return {
        "checked_at": stamp,
        "epoch_ms": now_ms,
        "status": status,
        "api": API,
        "origin": ORIGIN,
        "limits": {
            "slow_health_ms": SLOW_HEALTH_MS,
            "slow_week_ms": SLOW_WEEK_MS,
            "timeout_s": TIMEOUT_S,
        },
        "health": health,
        "week": week,
        "reasons": problems + slows,
    }


def _nums(entries: list[dict[str, Any]], check: str) -> list[float]:
    vals: list[float] = []
    for e in entries:
        val = (((e.get(check) or {}).get("timings_ms") or {}).get("total"))
        if isinstance(val, (int, float)) and val > 0:
            vals.append(float(val))
    return vals


def _avg(vals: list[float]) -> int | None:
    return int(round(sum(vals) / len(vals))) if vals else None


def _p95(vals: list[float]) -> int | None:
    if not vals:
        return None
    ordered = sorted(vals)
    idx = min(len(ordered) - 1, int(round(0.95 * (len(ordered) - 1))))
    return int(round(ordered[idx]))


def _max(vals: list[float]) -> int | None:
    return int(round(max(vals))) if vals else None


def window_stats(entries: list[dict[str, Any]]) -> dict[str, Any]:
    n = len(entries)
    ok = sum(1 for e in entries if e.get("status") == "ok")
    slow = sum(1 for e in entries if e.get("status") == "slow")
    down = sum(1 for e in entries if e.get("status") == "down")
    h = _nums(entries, "health")
    w = _nums(entries, "week")
    return {
        "checks": n,
        "ok": ok,
        "slow": slow,
        "down": down,
        "uptime_pct": round(100.0 * (n - down) / n, 2) if n else None,
        "health_ms": {"avg": _avg(h), "max": _max(h)},
        "week_ms": {"avg": _avg(w), "p95": _p95(w), "max": _max(w)},
    }


def build_summary(entries: list[dict[str, Any]], entry: dict[str, Any]) -> dict[str, Any]:
    now_ms = entry["epoch_ms"]
    day_cut = now_ms - 86400000
    last24 = [e for e in entries if isinstance(e.get("epoch_ms"), int) and e["epoch_ms"] >= day_cut]
    incidents = [e for e in entries if e.get("status") != "ok"]

    def last_at(status: str) -> str | None:
        for e in reversed(entries):
            if e.get("status") == status:
                return e.get("checked_at")
        return None

    per24 = window_stats(last24)
    per24["since"] = datetime.fromtimestamp(day_cut / 1000, timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    return {
        "updated_at": entry["checked_at"],
        "status": entry["status"],
        "api": API,
        "origin": ORIGIN,
        "limits": {
            "slow_health_ms": SLOW_HEALTH_MS,
            "slow_week_ms": SLOW_WEEK_MS,
            "timeout_s": TIMEOUT_S,
            "keep_days": KEEP_DAYS,
        },
        "monitor_since": entries[0]["checked_at"] if entries else None,
        "last_ok_at": last_at("ok"),
        "last_slow_at": last_at("slow"),
        "last_down_at": last_at("down"),
        "all_time": window_stats(entries),
        "last_24h": per24,
        "recent_incidents": [
            {"at": e.get("checked_at"), "status": e.get("status"), "reasons": e.get("reasons", [])}
            for e in reversed(incidents[-20:])
        ],
    }


def _t(stamp: Any) -> str:
    return str(stamp or "-").replace("T", " ").replace("Z", " UTC")


def _cell(text: Any, limit: int = 220) -> str:
    s = " ".join(str(text).split()).replace("|", "/").strip()
    if not s:
        return "-"
    return s if len(s) <= limit else s[: limit - 1] + "…"


def _v(x: Any) -> str:
    return "-" if x is None else str(x)


def _result(r: dict[str, Any]) -> str:
    if r.get("http", 0) == 0:
        return "FAILED"
    return "ok" if r.get("ok") else "FAILED"


def build_readme(summary: dict[str, Any], entry: dict[str, Any]) -> str:
    h = entry["health"]
    w = entry["week"]
    ht = h.get("timings_ms") or {}
    wt = w.get("timings_ms") or {}
    reasons = "; ".join(entry.get("reasons") or []) or "none"
    dupes = w.get("duplicate_names") or []
    dupe_text = "no duplicate names" if not dupes else "duplicate names: " + ", ".join(dupes)
    health_line = (
        "no response (" + _cell(h.get("error") or "network error", 140) + ")"
        if h.get("http", 0) == 0
        else f"HTTP {h.get('http')} in {_v(ht.get('total'))} ms (TTFB {_v(ht.get('ttfb'))} ms)"
    )
    week_line = (
        "no response (" + _cell(w.get("error") or "network error", 140) + ")"
        if w.get("http", 0) == 0
        else f"HTTP {w.get('http')} in {_v(wt.get('total'))} ms (TTFB {_v(wt.get('ttfb'))} ms), "
        f"{_v(w.get('players'))} players, {dupe_text}"
    )
    worker_line = (
        f"version {_v(h.get('version'))}, {_v(h.get('runs'))} runs, {_v(h.get('reviews'))} reviews, "
        f"{_v(h.get('votes'))} votes, backup age {_v(h.get('backup_age_min'))} min"
    )
    cors_line = f"`{h.get('cors') or 'missing'}` / `{w.get('cors') or 'missing'}`"

    def stats_row(label: str, s: dict[str, Any]) -> str:
        return (
            f"| {label} | {_v(s.get('checks'))} | {_v(s.get('ok'))} | {_v(s.get('slow'))} | {_v(s.get('down'))} "
            f"| {_v(s.get('uptime_pct'))}% | {_v((s.get('health_ms') or {}).get('avg'))} ms "
            f"| {_v((s.get('health_ms') or {}).get('max'))} ms | {_v((s.get('week_ms') or {}).get('avg'))} ms "
            f"| {_v((s.get('week_ms') or {}).get('p95'))} ms | {_v((s.get('week_ms') or {}).get('max'))} ms |"
        )

    incidents = summary.get("recent_incidents") or []
    incident_rows = [
        f"| {_t(i.get('at'))} | {_v(i.get('status'))} | {_cell('; '.join(i.get('reasons') or []) or '-')} |"
        for i in incidents
    ]
    incident_table = (
        ["| Time (UTC) | Status | Details |", "| --- | --- | --- |"] + incident_rows
        if incident_rows
        else ["No incidents recorded yet."]
    )

    lines = [
        "# Leaderboard health log",
        "",
        "This branch is written by `.github/workflows/leaderboard-health.yml` on `main`.",
        "The workflow checks the leaderboard API every 15 minutes and adds one JSON line per check to `leaderboard-health.jsonl`.",
        "It also refreshes `summary.json` and this file. It never changes the site on `main`.",
        "",
        f"- API: `{API}`",
        f"- Calls: `GET /api/health` and `GET /api/week?limit=50&days=7`, with `Origin: {ORIGIN}` (the same call the leaderboard page makes).",
        "- `ok`: both calls answer HTTP 200 with valid JSON, the right CORS header and `ok: true`, under the slow limits.",
        f"- `slow`: both calls work, but health is over {SLOW_HEALTH_MS} ms or week is over {SLOW_WEEK_MS} ms.",
        f"- `down`: timeout ({TIMEOUT_S} s), network error, HTTP other than 200, bad JSON, `ok` not true, no players list, or CORS missing or wrong.",
        "- The workflow run fails on `slow` or `down`, so the failure shows in the Actions tab and GitHub sends a notice.",
        f"- Times are UTC. The log keeps the last {KEEP_DAYS} days.",
        "",
        "## Latest check",
        "",
        "| Item | Value |",
        "| --- | --- |",
        f"| Status | **{str(entry.get('status', '')).upper()}** |",
        f"| Checked at | {_t(entry.get('checked_at'))} |",
        f"| Reasons | {_cell(reasons, 300)} |",
        f"| Health | {health_line} |",
        f"| Week | {week_line} |",
        f"| CORS (health / week) | {cors_line} |",
        f"| Worker | {worker_line} |",
        "",
        "## Last 24 hours and all recorded checks",
        "",
        "| Window | Checks | OK | Slow | Down | Uptime | Avg health | Max health | Avg week | p95 week | Max week |",
        "| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |",
        stats_row("Last 24 h", summary.get("last_24h") or {}),
        stats_row("All recorded", summary.get("all_time") or {}),
        "",
        f"Monitor since {_t(summary.get('monitor_since'))}. Last ok {_t(summary.get('last_ok_at'))}. "
        f"Last slow {_t(summary.get('last_slow_at'))}. Last down {_t(summary.get('last_down_at'))}.",
        "",
        "## Recent incidents (last 20)",
        "",
        *incident_table,
        "",
        "## What one log line holds",
        "",
        "Each `leaderboard-health.jsonl` line has `checked_at`, `status`, `reasons`, `health` and `week`.",
        "`health` holds the HTTP code, DNS / connect / TLS / TTFB / total times in ms, CORS header, worker version, counts and backup age.",
        "`week` holds the same timings plus the number of players and any duplicate names.",
        "`summary.json` holds the same totals as this page.",
        "",
    ]
    return "\n".join(lines)


def build_step_summary(entry: dict[str, Any], summary: dict[str, Any]) -> str:
    h = entry["health"]
    w = entry["week"]
    ht = h.get("timings_ms") or {}
    wt = w.get("timings_ms") or {}
    reasons = "; ".join(entry.get("reasons") or []) or "none"
    dupes = w.get("duplicate_names") or []

    def row(label: str, r: dict[str, Any], t: dict[str, Any]) -> str:
        return (
            f"| {label} | {_result(r)} | {_v(r.get('http'))} | {_v(t.get('total'))} | {_v(t.get('ttfb'))} "
            f"| {_v(t.get('dns'))} | {_v(t.get('tls'))} | {_v(r.get('cors') or 'missing')} |"
        )

    per24 = summary.get("last_24h") or {}
    lines = [
        f"## Leaderboard health: {str(entry.get('status', '')).upper()}",
        "",
        f"Checked at {_t(entry.get('checked_at'))} — `{API}`",
        "",
        "| Check | Result | HTTP | Total ms | TTFB ms | DNS ms | TLS ms | CORS |",
        "| --- | --- | --- | --- | --- | --- | --- | --- |",
        row("health", h, ht),
        row("week", w, wt),
        "",
        f"- Players on the board: {_v(w.get('players'))} ({'no duplicate names' if not dupes else 'duplicate names: ' + ', '.join(dupes)})",
        f"- Worker: version {_v(h.get('version'))}, {_v(h.get('runs'))} runs, backup age {_v(h.get('backup_age_min'))} min",
        f"- Reasons: {_cell(reasons, 400)}",
        f"- Last 24 h: {_v(per24.get('checks'))} checks, {_v(per24.get('ok'))} ok, {_v(per24.get('slow'))} slow, "
        f"{_v(per24.get('down'))} down, uptime {_v(per24.get('uptime_pct'))}%",
        f"- Limits: slow when health > {SLOW_HEALTH_MS} ms or week > {SLOW_WEEK_MS} ms; timeout {TIMEOUT_S} s",
        "",
    ]
    return "\n".join(lines) + "\n"


def append_log(folder: str, entry: dict[str, Any]) -> dict[str, Any]:
    os.makedirs(folder, exist_ok=True)
    log_path = os.path.join(folder, "leaderboard-health.jsonl")
    entries: list[dict[str, Any]] = []
    if os.path.exists(log_path):
        with open(log_path, "r", encoding="utf-8", errors="replace") as fh:
            for line in fh:
                line = line.strip()
                if not line:
                    continue
                try:
                    e = json.loads(line)
                except ValueError:
                    continue
                if isinstance(e, dict) and isinstance(e.get("epoch_ms"), int):
                    entries.append(e)
    cutoff = entry["epoch_ms"] - KEEP_DAYS * 86400000
    entries = [e for e in entries if e["epoch_ms"] >= cutoff]
    entries.append(entry)
    entries = entries[-MAX_ENTRIES:]
    entries.sort(key=lambda e: e["epoch_ms"])
    lines = "".join(json.dumps(e, ensure_ascii=False, separators=(",", ":")) + "\n" for e in entries)
    write_text(log_path, lines)
    summary = build_summary(entries, entry)
    write_text(os.path.join(folder, "summary.json"), json.dumps(summary, ensure_ascii=False, indent=2) + "\n")
    write_text(os.path.join(folder, "README.md"), build_readme(summary, entry))
    return summary


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Periodic health check for the leaderboard API.")
    parser.add_argument("--json-out", help="write the new entry as JSON here")
    parser.add_argument("--append-dir", help="append to DIR/leaderboard-health.jsonl and refresh summary.json + README.md")
    parser.add_argument("--summary", help="append a Markdown summary to this file (e.g. GITHUB_STEP_SUMMARY)")
    parser.add_argument("--quiet", action="store_true")
    args = parser.parse_args(argv)

    entry = build_entry()
    summary = None
    if args.append_dir:
        summary = append_log(args.append_dir, entry)
    if args.json_out:
        write_text(args.json_out, json.dumps(entry, ensure_ascii=False, indent=2) + "\n")
    if args.summary:
        if summary is None:
            summary = build_summary([entry], entry)
        folder = os.path.dirname(os.path.abspath(args.summary))
        os.makedirs(folder, exist_ok=True)
        with open(args.summary, "a", encoding="utf-8") as fh:
            fh.write(build_step_summary(entry, summary))
    if not args.quiet:
        print(json.dumps({
            "checked_at": entry["checked_at"],
            "status": entry["status"],
            "health_ms": (entry["health"].get("timings_ms") or {}).get("total"),
            "week_ms": (entry["week"].get("timings_ms") or {}).get("total"),
            "week_http": entry["week"].get("http"),
            "players": entry["week"].get("players"),
            "reasons": entry["reasons"],
        }, ensure_ascii=False))
    return {"ok": EXIT_OK, "slow": EXIT_SLOW, "down": EXIT_DOWN}.get(entry["status"], EXIT_DOWN)


if __name__ == "__main__":
    sys.exit(main())
