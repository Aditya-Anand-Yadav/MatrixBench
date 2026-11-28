#!/usr/bin/env python3
"""
MatrixBench runner
==================
Compiles (where needed) and runs every available language implementation,
validates each result, and writes results/raw.csv + results/system.json.

    python run_benchmarks.py                    # full run: 1k..5k, 5 repetitions
    python run_benchmarks.py --quick            # tiny run to check your setup
    python run_benchmarks.py --only c,cpp,java  # just some languages
    python run_benchmarks.py --reps 10 --sizes 1000,2000,3000,4000,5000

Languages whose toolchain is not installed are skipped with a message.
Then run:  python make_report.py
"""
import argparse
import csv
import json
import os
import platform
import shutil
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SRC = ROOT / "src"
BUILD = ROOT / "build"
RESULTS = ROOT / "results"
EXE = ".exe" if os.name == "nt" else ""


# --------------------------------------------------------------------------- #
# Language definitions
# --------------------------------------------------------------------------- #
def which_any(*names):
    for n in names:
        p = shutil.which(n)
        if p:
            return p
    return None


def build_c():
    cc = which_any("gcc", "clang")
    if not cc:
        return None, "no gcc/clang on PATH"
    out = BUILD / f"c_bench{EXE}"
    subprocess.run([cc, "-O2", "-o", str(out), str(SRC / "c" / "matrix_bench.c")], check=True)
    return [str(out)], None


def build_cpp():
    cxx = which_any("g++", "clang++")
    if not cxx:
        return None, "no g++/clang++ on PATH"
    out = BUILD / f"cpp_bench{EXE}"
    subprocess.run([cxx, "-O2", "-std=c++17", "-o", str(out), str(SRC / "cpp" / "matrix_bench.cpp")], check=True)
    return [str(out)], None


def build_java():
    if not (shutil.which("javac") and shutil.which("java")):
        return None, "no javac/java on PATH (install a JDK)"
    out = BUILD / "java"
    out.mkdir(exist_ok=True)
    subprocess.run(["javac", "-d", str(out), str(SRC / "java" / "MatrixBench.java")], check=True,
                   stderr=subprocess.DEVNULL)
    return ["java", "-Xmx2g", "-cp", str(out), "MatrixBench"], None


def build_python():
    return [sys.executable, str(SRC / "python" / "matrix_bench.py")], None


def build_r():
    if not shutil.which("Rscript"):
        return None, "no Rscript on PATH"
    return ["Rscript", str(SRC / "r" / "matrix_bench.R")], None


def build_node():
    if not shutil.which("node"):
        return None, "no node on PATH"
    return ["node", str(SRC / "javascript" / "matrix_bench.js")], None


# MATLAB / Octave take sizes as a numeric vector, not "1000,2000".
def matlab_cmd(sizes, reps, exe_kind):
    vec = "[" + " ".join(str(s) for s in sizes) + "]"
    call = f"matrix_bench({vec},{reps})"
    folder = str(SRC / "matlab")
    if exe_kind == "matlab":
        return ["matlab", "-batch", f"addpath('{folder}'); {call}"]
    return ["octave-cli", "--quiet", "--eval", f"addpath('{folder}'); {call}"]


def build_matlab():
    if shutil.which("matlab"):
        return "matlab", None
    if shutil.which("octave-cli") or shutil.which("octave"):
        return "octave", None
    return None, "no matlab or octave on PATH"


# key -> (display name, builder, max repetitions)
# Octave's interpreted loops are ~50x slower than MATLAB's JIT, so it is capped.
LANGS = {
    "c": ("C", build_c, None),
    "cpp": ("C++", build_cpp, None),
    "java": ("Java", build_java, None),
    "python": ("Python", build_python, None),
    "r": ("R", build_r, None),
    "matlab": ("MATLAB/Octave", build_matlab, None),
    "javascript": ("JavaScript", build_node, None),
}
OCTAVE_REP_CAP = 2


# --------------------------------------------------------------------------- #
# System information (goes into the README so results are reproducible)
# --------------------------------------------------------------------------- #
def cmd_out(cmd):
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=20)
        text = (r.stdout + r.stderr).strip().splitlines()
        text = [t for t in text if t and "Picked up" not in t and "DISPLAY" not in t]
        return text[0].strip() if text else ""
    except Exception:
        return ""


def cpu_name():
    try:
        if sys.platform.startswith("linux"):
            for line in open("/proc/cpuinfo"):
                if line.lower().startswith("model name"):
                    return line.split(":", 1)[1].strip()
        if sys.platform == "darwin":
            return cmd_out(["sysctl", "-n", "machdep.cpu.brand_string"])
        if os.name == "nt":
            import winreg
            k = winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, r"HARDWARE\DESCRIPTION\System\CentralProcessor\0")
            return winreg.QueryValueEx(k, "ProcessorNameString")[0].strip()
    except Exception:
        pass
    return platform.processor() or "unknown"


def ram_gb():
    try:
        if sys.platform.startswith("linux"):
            for line in open("/proc/meminfo"):
                if line.startswith("MemTotal"):
                    return round(int(line.split()[1]) / 1024 / 1024, 1)
        if sys.platform == "darwin":
            return round(int(cmd_out(["sysctl", "-n", "hw.memsize"])) / 1024 ** 3, 1)
        if os.name == "nt":
            import ctypes

            class MS(ctypes.Structure):
                _fields_ = [("l", ctypes.c_ulong), ("m", ctypes.c_ulong), ("total", ctypes.c_ulonglong),
                            ("a", ctypes.c_ulonglong), ("b", ctypes.c_ulonglong), ("c", ctypes.c_ulonglong),
                            ("d", ctypes.c_ulonglong), ("e", ctypes.c_ulonglong), ("f", ctypes.c_ulonglong)]
            ms = MS()
            ms.l = ctypes.sizeof(MS)
            ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(ms))
            return round(ms.total / 1024 ** 3, 1)
    except Exception:
        pass
    return None


def system_info(ran):
    info = {
        "date": time.strftime("%Y-%m-%d %H:%M"),
        "os": platform.platform(),
        "cpu": cpu_name(),
        "logical_cores": os.cpu_count(),
        "ram_gb": ram_gb(),
        "tools": {},
    }
    tools = {
        "c": ["gcc", "--version"] if shutil.which("gcc") else ["clang", "--version"],
        "cpp": ["g++", "--version"] if shutil.which("g++") else ["clang++", "--version"],
        "java": ["java", "-version"],
        "python": [sys.executable, "--version"],
        "r": ["Rscript", "--version"],
        "javascript": ["node", "--version"],
    }
    for key in ran:
        if key in tools:
            info["tools"][LANGS[key][0]] = cmd_out(tools[key])
        elif key == "matlab":
            exe = "matlab" if shutil.which("matlab") else ("octave-cli" if shutil.which("octave-cli") else "octave")
            info["tools"][LANGS[key][0]] = cmd_out([exe, "--version"]) if exe != "matlab" else "MATLAB"
    try:
        import numpy
        info["tools"]["NumPy"] = numpy.__version__
    except ImportError:
        pass
    return info


# --------------------------------------------------------------------------- #
# Running
# --------------------------------------------------------------------------- #
def run_and_collect(cmd, label, sizes):
    """Run a command, stream its RESULT lines, validate checksums."""
    rows = []
    proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, bufsize=1)
    for line in proc.stdout:
        line = line.strip()
        if not line.startswith("RESULT,"):
            continue
        _, lang, variant, n, run, secs, chk = line.split(",")
        n, secs, chk = int(n), float(secs), float(chk)
        expected = float(n) * n * (n - 1)           # sum of (i + j) over an n x n matrix
        if chk != expected:
            proc.kill()
            sys.exit(f"\nCHECKSUM MISMATCH in {label}: n={n} got {chk:.0f}, expected {expected:.0f}. "
                     "The program is not filling the matrix correctly.")
        rows.append([lang, variant, n, int(run), secs, int(chk)])
        print(f"  {lang:<11}{variant:<11}n={n:<5} run {run}: {secs:9.4f} s", flush=True)
    err = proc.stderr.read()
    if proc.wait() != 0:
        print(f"  !! {label} exited with code {proc.returncode}:\n{err.strip()[:600]}")
        return []
    return rows


def main():
    ap = argparse.ArgumentParser(description="MatrixBench runner")
    ap.add_argument("--sizes", default="1000,2000,3000,4000,5000", help="comma-separated N values")
    ap.add_argument("--reps", type=int, default=5, help="timed repetitions per size (default 5)")
    ap.add_argument("--only", default="", help="comma-separated subset of: " + ",".join(LANGS))
    ap.add_argument("--skip", default="", help="comma-separated languages to skip")
    ap.add_argument("--quick", action="store_true", help="sizes 200,400,600 x 2 reps (setup check only)")
    ap.add_argument("--out", default=str(RESULTS), help="output folder")
    args = ap.parse_args()

    if args.quick:
        args.sizes, args.reps = "200,400,600", 2
    sizes = [int(s) for s in args.sizes.split(",")]
    only = [s for s in args.only.split(",") if s]
    skip = set(s for s in args.skip.split(",") if s)
    for k in only + list(skip):
        if k not in LANGS:
            sys.exit(f"unknown language '{k}'. choose from: {', '.join(LANGS)}")

    BUILD.mkdir(exist_ok=True)
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)

    all_rows, ran = [], []
    for key in (only or LANGS):
        if key in skip:
            continue
        name, builder, _ = LANGS[key]
        print(f"\n=== {name} ===")
        try:
            built, why = builder()
        except subprocess.CalledProcessError as e:
            print(f"  skipped: build failed ({e})")
            continue
        if built is None:
            print(f"  skipped: {why}")
            continue

        reps = args.reps
        if key == "matlab":
            kind = built
            if kind == "octave":
                reps = min(reps, OCTAVE_REP_CAP)
                print(f"  (Octave detected: loops are slow, using {reps} repetitions. Real MATLAB is much faster.)")
            cmd = matlab_cmd(sizes, reps, kind)
        else:
            cmd = built + [",".join(map(str, sizes)), str(reps)]
        rows = run_and_collect(cmd, name, sizes)
        if rows:
            all_rows += rows
            ran.append(key)

    if not all_rows:
        sys.exit("\nNo benchmarks ran. Install at least a C compiler or Python and try again.")

    with open(out / "raw.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["language", "variant", "n", "run", "seconds", "checksum"])
        w.writerows(all_rows)
    with open(out / "system.json", "w") as f:
        json.dump(system_info(ran), f, indent=2)

    print(f"\nDone. {len(all_rows)} measurements written to {out / 'raw.csv'}")
    print("Next: python make_report.py")


if __name__ == "__main__":
    main()
