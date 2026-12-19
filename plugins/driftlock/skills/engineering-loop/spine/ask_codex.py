"""Ask the reviewer (the Codex CLI) to answer one request, read-only, and save its answer.

    python .agents/ask_codex.py <request name> [--model MODEL] [--effort LEVEL] [--minutes N]

It reads `.agents/CODEX_BRIEF.md` and `.agents/codex_requests/<request name>`, runs
`codex exec --sandbox read-only` from the repository root with both as the prompt, and saves the
reviewer's final message as `.agents/codex_responses/<request name>`. The read-only sandbox stops
the reviewer from changing repository files. The Codex CLI itself writes the final message to a
temporary file in `.agents/codex_responses/`; this script then saves it under the request's name.
It never overwrites a saved response: give a new request a new name.

Exit codes: 0 the answer's last line is exactly VERDICT: GREENLIGHT; 2 it is exactly VERDICT: HOLD;
3 an answer was saved without one such final line, or with another line that names a verdict (a
sidecar request, or a malformed or conditional review); 1 nothing was saved.

It checks once, before starting, that `.agents/` and `.agents/codex_responses/` are plain folders.
It does not guard against another program replacing them while it runs; a program that can do
that can already change any file in the repository.

Copy this file, CODEX_BRIEF.md and REQUEST_TEMPLATE.md into the repository's `.agents/` folder, and
add `.agents/codex_requests/` and `.agents/codex_responses/` to `.gitignore`.
"""
import argparse
import math
import os
import re
import shutil
import signal
import subprocess
import sys
import uuid
from pathlib import Path

INVOKED = Path(os.path.abspath(__file__)).parent
AGENTS = INVOKED.resolve()
ROOT = AGENTS.parent
NAME = re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]{0,99}")
MODEL = re.compile(r"[A-Za-z0-9][A-Za-z0-9._:-]{0,63}")
DECORATION = re.compile(r"[*_`>#]")
VERDICT_LINE = re.compile(r"VERDICT\s*:", re.I)
VERDICT = re.compile(r"VERDICT\s*:\s*(GREENLIGHT|HOLD)\.?", re.I)


def stop(message):
    print(f"ask_codex: {message}", file=sys.stderr)
    sys.exit(1)


def kill_tree(proc):
    """End the reviewer and anything it started: on Windows `codex` is usually a .cmd launcher."""
    try:
        if os.name == "nt":
            import ctypes
            folder = ctypes.create_unicode_buffer(260)
            if ctypes.windll.kernel32.GetSystemDirectoryW(folder, 260):
                taskkill = Path(folder.value) / "taskkill.exe"
                subprocess.run([str(taskkill), "/T", "/F", "/PID", str(proc.pid)], capture_output=True)
        else:
            os.killpg(proc.pid, signal.SIGKILL)
    except OSError:
        pass
    proc.kill()
    proc.wait()


def verdict_of(answer):
    """GREENLIGHT or HOLD only when the last non-blank line is exactly that verdict, apart from
    Markdown bold or heading marks, and no other line names a verdict."""
    lines = [" ".join(DECORATION.sub("", line).split()) for line in answer.splitlines()]
    lines = [line for line in lines if line]
    hits = [i for i, line in enumerate(lines) if VERDICT_LINE.match(line)]
    if len(hits) != 1 or hits[0] != len(lines) - 1:
        return None
    exact = VERDICT.fullmatch(lines[-1])
    return exact.group(1).upper() if exact else None


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("request", help="file name in .agents/codex_requests/, for example 001-diff-login.md")
    ap.add_argument("--model", help="the Codex model to use; default: Codex's own default")
    ap.add_argument("--effort", choices=("low", "medium", "high", "xhigh"), help="reasoning effort")
    ap.add_argument("--minutes", type=float, default=30, help="give up after this many minutes (default 30)")
    a = ap.parse_args()

    name = a.request if a.request.endswith(".md") else a.request + ".md"
    if not NAME.fullmatch(name) or ".." in name:
        stop(f"{a.request!r} is not a plain file name; use letters, digits, '.', '_' and '-' only")
    if a.model is not None and not MODEL.fullmatch(a.model):
        stop(f"{a.model!r} is not a model name")
    if not (math.isfinite(a.minutes) and a.minutes > 0):
        stop("--minutes must be a number more than 0")

    if INVOKED.is_symlink() or AGENTS != INVOKED.parent.resolve() / INVOKED.name:
        stop(f"{INVOKED.name} is a link to somewhere else; keep the helper in a plain folder in the repository")
    brief = AGENTS / "CODEX_BRIEF.md"
    request = AGENTS / "codex_requests" / name
    responses = AGENTS / "codex_responses"
    response = responses / name
    partial = responses / f"{name}.{uuid.uuid4().hex[:12]}.partial"
    for needed in (brief, request):
        if not needed.is_file():
            stop(f"{needed.relative_to(ROOT).as_posix()} does not exist")
    responses.mkdir(exist_ok=True)
    if responses.is_symlink() or responses.resolve() != AGENTS / "codex_responses":
        stop(".agents/codex_responses is a link to somewhere else; make it a plain folder")
    if os.path.lexists(response):
        stop(f"{response.relative_to(ROOT).as_posix()} already exists; give the new request a new name")
    codex = shutil.which("codex")
    if not codex:
        stop("the codex command is not installed or not on PATH")

    prompt = (brief.read_text(encoding="utf-8").rstrip() + "\n\n---\n\n# Request: " + name + "\n\n"
              + request.read_text(encoding="utf-8"))
    # Run from the repository root and pass only fixed or checked arguments: no path from outside
    # the repository is put on the command line, and the output file is named relative to it.
    cmd = [codex, "exec", "--sandbox", "read-only", "--color", "never",
           "-o", (Path(AGENTS.name) / "codex_responses" / partial.name).as_posix()]
    if a.model:
        cmd += ["--model", a.model]
    if a.effort:
        cmd += ["-c", f"model_reasoning_effort={a.effort}"]
    cmd.append("-")
    proc = subprocess.Popen(cmd, cwd=str(ROOT), stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                            stderr=subprocess.PIPE, start_new_session=(os.name != "nt"))
    try:
        _, err = proc.communicate(prompt.encode("utf-8"), timeout=a.minutes * 60)
    except subprocess.TimeoutExpired:
        kill_tree(proc)
        partial.unlink(missing_ok=True)
        stop(f"the reviewer did not finish within {a.minutes:g} minutes and was stopped; nothing was saved")
    answer = partial.read_text(encoding="utf-8", errors="replace") if partial.is_file() else ""
    partial.unlink(missing_ok=True)
    if proc.returncode != 0 or not answer.strip():
        tail = err.decode("utf-8", "replace").strip().splitlines()[-15:]
        stop("the reviewer failed (exit %d); nothing was saved\n%s" % (proc.returncode, "\n".join(tail)))
    try:
        # "x" creates the file only if nothing has that name, so another run that finished first
        # is never overwritten.
        with open(response, "x", encoding="utf-8", newline="") as out:
            out.write(answer)
    except FileExistsError:
        stop(f"{response.relative_to(ROOT).as_posix()} was saved by another run first; this answer was not saved")

    verdict = verdict_of(answer)
    print(f"saved {response.relative_to(ROOT).as_posix()}")
    if verdict is None:
        print("VERDICT: none (no single verdict line at the end)")
        return 3
    print(f"VERDICT: {verdict}")
    return 0 if verdict == "GREENLIGHT" else 2


if __name__ == "__main__":
    sys.exit(main())
