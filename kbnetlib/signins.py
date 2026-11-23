"""Daily check of this machine's MCP sign-ins, sent in the heartbeat.

Lapsed sign-ins are the commonest way a person's scheduled routines fail
silently: a connector "needs authentication", the routine runs degraded, and
nobody notices for weeks. Once a day kbnet runs `claude mcp list` (it also
lists the person's claude.ai connectors) and puts a short summary in
health.json: connector names and states only, never URLs, tokens or output.
The company KB tells the person in their Margo brief.

Never breaks a cycle: any problem becomes `error` in the summary.
"""
import json
import os
import re
import shutil
import subprocess
from datetime import datetime, timezone

from . import config

CHECK_EVERY_HOURS = 24
TIMEOUT_S = 120
_CANDIDATES = (
    "~/.local/bin/claude",
    "~/.claude/local/claude",
    "/opt/homebrew/bin/claude",
    "/usr/local/bin/claude",
)
_LINE = re.compile(r"^(?P<name>[^:]+?):\s.*\s-\s(?P<status>.+?)\s*$")


def _now():
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _cache_path():
    return os.path.join(config.paths()["home"], "signins.json")


def find_claude():
    for c in _CANDIDATES:
        p = os.path.expanduser(c)
        if os.path.isfile(p) and os.access(p, os.X_OK):
            return p
    return shutil.which("claude")


def classify(status):
    s = status.lower()
    if "needs authentication" in s or "needs auth" in s or "sign in" in s:
        return "needs_signin"
    if "connected" in s and "fail" not in s and "not" not in s:
        return "ok"
    return "failed"


def parse(output):
    """{'ok': n, 'needs_signin': [names], 'failed': [names]} from `claude mcp list`."""
    result = {"ok": 0, "needs_signin": [], "failed": []}
    for raw in output.splitlines():
        line = raw.strip()
        m = _LINE.match(line)
        if not m:
            continue
        name, state = m.group("name").strip(), classify(m.group("status"))
        if state == "ok":
            result["ok"] += 1
        else:
            result[state].append(name)
    result["needs_signin"].sort()
    result["failed"].sort()
    return result


def _run(binary):
    env = dict(os.environ)
    env["PATH"] = ":".join([os.path.dirname(binary), "/opt/homebrew/bin", "/usr/local/bin",
                            env.get("PATH", "/usr/bin:/bin")])
    proc = subprocess.run([binary, "mcp", "list"], capture_output=True, text=True,
                          timeout=TIMEOUT_S, env=env, stdin=subprocess.DEVNULL)
    return proc.returncode, proc.stdout + "\n" + proc.stderr


def _due(cached):
    try:
        then = datetime.strptime(cached["checked_at"], "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)
    except (KeyError, TypeError, ValueError):
        return True
    return (datetime.now(timezone.utc) - then).total_seconds() >= CHECK_EVERY_HOURS * 3600


def check(log=print, force=False):
    """The latest summary, refreshed at most once a day. Always returns a dict."""
    path = _cache_path()
    cached = None
    try:
        with open(path, encoding="utf-8") as f:
            cached = json.load(f)
    except (OSError, ValueError):
        pass
    if cached and not force and not _due(cached):
        return cached

    summary = {"checked_at": _now(), "ok": 0, "needs_signin": [], "failed": [], "error": None}
    binary = find_claude()
    if not binary:
        summary["error"] = "claude CLI not found"
    else:
        try:
            code, out = _run(binary)
            parsed = parse(out)
            summary.update(parsed)
            if code != 0 and not (parsed["ok"] or parsed["needs_signin"] or parsed["failed"]):
                summary["error"] = f"claude mcp list exited {code}"
        except subprocess.TimeoutExpired:
            summary["error"] = f"claude mcp list timed out after {TIMEOUT_S}s"
        except OSError as e:
            summary["error"] = f"claude mcp list could not run: {e.__class__.__name__}"
    if summary["needs_signin"]:
        log(f"  sign-in needed: {', '.join(summary['needs_signin'])}")
    try:
        with open(path, "w", encoding="utf-8") as f:
            json.dump(summary, f, indent=2)
            f.write("\n")
    except OSError:
        pass
    return summary
