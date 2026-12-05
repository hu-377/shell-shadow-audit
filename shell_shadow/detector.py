"""Detect shell startup shadowing of commonly used commands."""

import os
import re

DEFAULT_WATCH = ("curl", "whoami", "sudo", "git", "python3", "mysql")
STARTUP_FILES = (".bashrc", ".bash_profile", ".profile", ".zshrc")
SYSTEM_BIN_DIRS = ("/usr/bin", "/bin", "/usr/local/bin")

ALIAS_RE = re.compile(r"^\s*alias\s+([A-Za-z0-9_.-]+)\s*=")
FUNC_RE = re.compile(r"^\s*([A-Za-z0-9_.-]+)\s*\(\s*\)\s*\{")


def scan_startup(home, watch=DEFAULT_WATCH, files=STARTUP_FILES):
    """Return alias/function definitions in startup files that shadow watched commands."""
    hits = []
    watched = set(watch)
    for name in files:
        path = os.path.join(home, name)
        if not os.path.isfile(path):
            continue
        with open(path, encoding="utf-8", errors="replace") as handle:
            for lineno, line in enumerate(handle, 1):
                stripped = line.strip()
                alias_match = ALIAS_RE.match(stripped)
                if alias_match and alias_match.group(1) in watched:
                    hits.append({
                        "kind": "startup-alias",
                        "file": path,
                        "line": lineno,
                        "name": alias_match.group(1),
                        "text": stripped,
                    })
                    continue
                func_match = FUNC_RE.match(stripped)
                if func_match and func_match.group(1) in watched:
                    hits.append({
                        "kind": "startup-function",
                        "file": path,
                        "line": lineno,
                        "name": func_match.group(1),
                        "text": stripped,
                    })
    return hits


def _is_system_dir(path):
    normalized = os.path.normpath(path).casefold()
    for directory in SYSTEM_BIN_DIRS:
        if normalized == os.path.normpath(directory).casefold():
            return True
        if os.path.isdir(directory):
            real = os.path.realpath(path).casefold()
            if real == os.path.realpath(directory).casefold():
                return True
    return False


def scan_path(path_value, watch=DEFAULT_WATCH):
    """Return watched executables found in PATH directories before system bin dirs."""
    hits = []
    watched = set(watch)
    seen_system_dir = False
    for directory in path_value.split(os.pathsep):
        if not directory:
            continue
        if _is_system_dir(directory):
            seen_system_dir = True
            continue
        if seen_system_dir:
            continue
        if not os.path.isdir(directory):
            continue
        for name in sorted(watched):
            candidate = os.path.join(directory, name)
            if os.path.isfile(candidate) and os.access(candidate, os.X_OK):
                hits.append({
                    "kind": "path-shim",
                    "file": candidate,
                    "line": 0,
                    "name": name,
                    "text": candidate,
                })
    return hits


def scan(home, path_value=None, watch=DEFAULT_WATCH):
    """Scan both startup files and PATH directories."""
    hits = scan_startup(home, watch)
    if path_value:
        hits.extend(scan_path(path_value, watch))
    return {
        "home": os.path.abspath(home),
        "watch": list(watch),
        "hits": hits,
    }


def format_text(result):
    lines = ["HOME = " + result["home"]]
    if not result["hits"]:
        lines.append("NO_SHADOW")
        return "\n".join(lines)
    for hit in result["hits"]:
        location = hit["file"]
        if hit["line"]:
            location = "%s:%d" % (location, hit["line"])
        lines.append("%s [%s] %s" % (location, hit["kind"], hit["text"]))
    return "\n".join(lines)
