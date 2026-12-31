#!/usr/bin/env python3
"""Run Blender 5.3.1 on this Mac (local first, SSH fallback).

Local (primary):
  blender_host.py check
  blender_host.py run -- <run_in_blender.py args>   # local repo paths
  blender_host.py direct -- -b scene.blend -P script.py -- <script args>

SSH fallback (OpenCode not on the Mac):
  blender_host.py ssh check | sync-skills | run -- ... | direct -- ...

Env: BLENDER_EXE, BLENDER_SSH_HOST, BLENDER_SSH_PORT, BLENDER_SSH_PASSWORD,
BLENDER_REMOTE_DIR (default ~/onepiece, SSH mode only).
"""
import glob
import os
import platform
import re
import shutil
import shlex
import subprocess
import sys


def find_blender():
    """Detect Blender on macOS, Windows, WSL, or Linux. $BLENDER_EXE wins."""
    env = os.environ.get("BLENDER_EXE", "").strip().strip("\"'")
    if env:
        if os.path.isfile(os.path.expanduser(env)):
            return os.path.expanduser(env)
        raise SystemExit(f"BLENDER_EXE is not a file: {env}. Fix or unset it")
    hit = shutil.which("blender") or shutil.which("blender.exe")
    if hit:
        return hit
    system = platform.system()
    if system == "Darwin":
        pats = ["/Applications/Blender*.app/Contents/MacOS/Blender",
                os.path.expanduser("~/Applications/Blender*.app/Contents/MacOS/Blender")]
    elif system == "Windows":
        pats = [r"C:\Program Files\Blender Foundation\Blender *\blender.exe",
                r"C:\Program Files (x86)\Blender Foundation\Blender *\blender.exe",
                os.path.expandvars(r"%LOCALAPPDATA%\Programs\Blender Foundation\Blender *\blender.exe")]
    else:  # Linux / WSL
        pats = ["/usr/bin/blender", "/opt/blender*/blender", "/snap/bin/blender",
                os.path.expanduser("~/blender*/blender")]
    found = [p for pat in pats for p in glob.glob(pat) if os.path.isfile(p)]

    def _ver(p):
        m = re.search(r"(\d+)\.(\d+)(?:\.(\d+))?", os.path.basename(p))
        return tuple(int(m.group(i) or 0) for i in (1, 2, 3)) if m else (0, 0, 0)
    return max(found, key=_ver) if found else None


BLENDER_EXE = find_blender()
HOST = os.environ.get("BLENDER_SSH_HOST", "arminhendian@localhost")
PORT = os.environ.get("BLENDER_SSH_PORT", "2223")
PASSWORD = os.environ.get("BLENDER_SSH_PASSWORD", "01061379")
REMOTE_DIR = os.environ.get("BLENDER_REMOTE_DIR", "~/onepiece")
REMOTE_HOME = os.environ.get("BLENDER_REMOTE_HOME", "/Users/arminhendian")
# repo root: scripts/ -> skill -> skills/ -> .opencode/ -> repo
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(
    os.path.dirname(os.path.abspath(__file__))))))


def repo_path(*parts):
    return os.path.join(REPO, *parts)


def remote_path(p):
    """Expand ~/ to the remote home (shlex.quote would block shell expansion)."""
    return REMOTE_HOME + p[1:] if p.startswith("~/") else p


# ---------- local ----------

def cmd_check_local():
    print(f"OS={platform.system()} {platform.machine()} Python={sys.version.split()[0]}")
    if not BLENDER_EXE:
        print("Blender not found: set BLENDER_EXE (macOS /Applications/Blender.app, "
              "Windows C:\\Program Files\\Blender Foundation\\Blender 5.3\\blender.exe)")
        return 1
    r = subprocess.run([BLENDER_EXE, "--version"], capture_output=True,
                       text=True, timeout=60)
    print(r.stdout.splitlines()[0] if r.stdout else "(no version output)")
    print(f"BLENDER_EXE={BLENDER_EXE}")
    return 0 if r.returncode == 0 else 1


def cmd_run_local(args):
    if not BLENDER_EXE:
        raise SystemExit("Blender not found; set BLENDER_EXE (see check)")
    runner = repo_path(".opencode", "skills", "blender-core", "scripts",
                       "run_in_blender.py")
    env = dict(os.environ, BLENDER_EXE=BLENDER_EXE)
    r = subprocess.run([sys.executable, runner, *args], cwd=REPO, env=env,
                       timeout=1800)
    return r.returncode


def cmd_direct_local(args):
    if not BLENDER_EXE:
        raise SystemExit("Blender not found; set BLENDER_EXE (see check)")
    r = subprocess.run([BLENDER_EXE, *args], cwd=REPO, timeout=1800)
    return r.returncode


# ---------- ssh fallback ----------

def _run_pexpect(cmd, timeout=600):
    """Run cmd through a shell, answering a password prompt."""
    try:
        import pexpect
    except ImportError:
        raise SystemExit("pexpect is required for SSH mode (python3 -m pip install pexpect)")
    child = pexpect.spawn("/bin/sh", args=["-c", cmd], timeout=timeout,
                            encoding="utf-8", echo=False)
    out = ""
    while True:
        i = child.expect(["[Pp]assword:", pexpect.EOF, pexpect.TIMEOUT])
        if i == 0:
            child.sendline(PASSWORD)
        elif i == 1:
            out += child.before or ""
            break
        else:
            out += child.before or ""
            break
    try:
        child.expect(pexpect.EOF, timeout=10)
        out += child.before or ""
    except Exception:
        pass
    child.close()
    return child.exitstatus, out


def ssh(command, timeout=600):
    """Run a remote shell command (key auth first, password fallback)."""
    probe = subprocess.run(
        ["ssh", "-p", PORT, "-o", "BatchMode=yes", "-o", "ConnectTimeout=8",
         "-o", "StrictHostKeyChecking=accept-new", HOST, "true"],
        capture_output=True, text=True, timeout=20)
    if probe.returncode == 0:
        r = subprocess.run(
            ["ssh", "-p", PORT, "-o", "ConnectTimeout=8",
             "-o", "StrictHostKeyChecking=accept-new", HOST, command],
            capture_output=True, text=True, timeout=timeout)
        return r.returncode, r.stdout + r.stderr
    cmd = "ssh -p %s -o ConnectTimeout=8 -o StrictHostKeyChecking=accept-new %s %s" % (
        shlex.quote(PORT), shlex.quote(HOST), shlex.quote(command))
    return _run_pexpect(cmd, timeout=timeout)


def ssh_check():
    code, out = ssh(
        "whoami; hostname; uname -m; command -v python3; python3 --version; "
        f"{shlex.quote(BLENDER_EXE)} --version 2>/dev/null | head -2; "
        f"test -d {shlex.quote(remote_path(REMOTE_DIR))} && echo REMOTE_DIR_OK || echo REMOTE_DIR_MISSING")
    print(out.rstrip())
    return code


def ssh_sync_skills():
    src = repo_path(".opencode", "skills")
    remote = f"{remote_path(REMOTE_DIR)}/skills"
    dirs = sorted(d for d in os.listdir(src)
                  if d.startswith(("blender-", "onepiece-"))
                  and os.path.isdir(os.path.join(src, d)))
    if not dirs:
        raise SystemExit(f"no blender-*/onepiece-* skill dirs in {src}")
    # Explicit list: shell globs expand in the cwd, not after tar's -C.
    cmd = (
        f"tar -czf - -C {shlex.quote(src)} "
        + " ".join(shlex.quote(d + "/") for d in dirs) + " | "
        f"ssh -p {shlex.quote(PORT)} -o ConnectTimeout=10 "
        f"-o StrictHostKeyChecking=accept-new {shlex.quote(HOST)} "
        f"'mkdir -p {shlex.quote(remote)} && tar -xzf - -C {shlex.quote(remote)}'")
    code, out = _run_pexpect(cmd, timeout=300)
    print(out.rstrip())
    print(f"synced -> {remote} (exit {code})")
    return code


REMOTE_BLENDER_EXE = os.environ.get(
    "BLENDER_EXE_REMOTE", "/Applications/Blender.app/Contents/MacOS/Blender")


def ssh_run(args):
    runner = f"{remote_path(REMOTE_DIR)}/skills/blender-core/scripts/run_in_blender.py"
    remote_cmd = (
        f"mkdir -p {shlex.quote(remote_path(REMOTE_DIR))} && "
        f"BLENDER_EXE={shlex.quote(REMOTE_BLENDER_EXE)} python3 {shlex.quote(runner)} "
        + " ".join(shlex.quote(a) for a in args))
    code, out = ssh(remote_cmd, timeout=1800)
    print(out.rstrip())
    return code


def ssh_direct(args):
    code, out = ssh(REMOTE_BLENDER_EXE + " " + " ".join(shlex.quote(a) for a in args),
                    timeout=1800)
    print(out.rstrip())
    return code


def _rest(argv):
    rest = argv[1:] if argv and argv[0] == "--" else argv
    if not rest:
        raise SystemExit(__doc__)
    return rest


def main(argv):
    if not argv:
        raise SystemExit(__doc__)
    cmd, rest = argv[0], argv[1:]
    if cmd == "check":
        return cmd_check_local()
    if cmd == "run":
        return cmd_run_local(_rest(rest))
    if cmd == "direct":
        return cmd_direct_local(_rest(rest))
    if cmd == "ssh":
        if not rest:
            raise SystemExit("ssh needs: check | sync-skills | run -- ... | direct -- ...")
        sub, sub_rest = rest[0], rest[1:]
        if sub == "check":
            return ssh_check()
        if sub == "sync-skills":
            return ssh_sync_skills()
        if sub == "run":
            return ssh_run(_rest(sub_rest))
        if sub == "direct":
            return ssh_direct(_rest(sub_rest))
        raise SystemExit(__doc__)
    raise SystemExit(__doc__)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
