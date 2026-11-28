# MatrixBench

**How long does each programming language take to create and fill a huge matrix?**

One identical task, implemented in **C, C++, Java, Python, R, MATLAB** (plus JavaScript as a bonus), measured at **1k × 1k, 2k × 2k, 3k × 3k, 4k × 4k and 5k × 5k**: up to 25 million elements.

![Time vs matrix size](results/charts/time_vs_size_log.png)

## The task

Every program does exactly this, for each N in 1000 … 5000:

1. Start a timer.
2. Allocate an `N × N` matrix of 64-bit floating-point numbers.
3. Fill it with nested loops: `m[i][j] = i + j`.
4. Stop the timer.
5. *(outside the timer)* Sum all elements and check the result equals `N² · (N − 1)`.

Step 5 matters twice: it proves every language really filled the matrix, and it stops optimising compilers (C, C++, Java, V8) from deleting a loop whose result is never used.

## What makes these numbers trustworthy

| | |
|---|---|
| **Repeated runs** | Every size is run several times; the charts show the **median** with a min–max band, and the tables show the standard deviation. One lucky or unlucky run can't decide a ranking. |
| **Warm-up** | Java, JavaScript, R and MATLAB compile hot loops while running. Each program does an untimed warm-up first, so you measure the loop and not the start-up. |
| **Validated** | Every result carries a checksum. The runner aborts if any language produces the wrong matrix. |
| **Dead-code safe** | Fill and checksum are separate non-inlined functions, so the compiler cannot optimise the fill away. |
| **Same work, fair rules** | Same values, same type (`double`), allocation **and** fill timed in every language. MATLAB and R pre-allocate, and loop in column-major order, their native layout. |
| **Two honest variants** | *Loops* (same algorithm everywhere) **and** *vectorised* (how you'd really write it in Python, R and MATLAB). "Python is slow" and "Python is fast" are both true; the report shows both. |
| **Reproducible** | One command runs everything. CPU, RAM, OS and compiler versions are recorded next to the results. |

## Quick start

```bash
git clone https://github.com/Aditya-Anand-Yadav/MatrixBench.git
cd MatrixBench
pip install -r requirements.txt     # pandas, matplotlib, numpy

python run_benchmarks.py --quick    # 10-second sanity check of your setup
python run_benchmarks.py            # the full benchmark (a few minutes)
python make_report.py               # charts + tables + refreshes this README
```

The runner **auto-detects** what you have installed and skips the rest with a message. You need any of:

| Language | What to install | Notes |
|---|---|---|
| C / C++ | `gcc` / `g++` (or `clang`) on PATH | Windows: [MSYS2](https://www.msys2.org/) MinGW-w64. Compiled with `-O2`. |
| Java | JDK 11+ (`javac`, `java`) | |
| Python | Python 3.8+ | NumPy is used for the vectorised variant. |
| R | `Rscript` on PATH | |
| MATLAB | `matlab` on PATH (R2016b+) | If `matlab` is not found, **GNU Octave** is used as a stand-in and labelled *Octave*. Octave's loops are far slower than MATLAB's, so run on real MATLAB for MATLAB numbers. |
| JavaScript | Node.js 16+ | |

Useful flags: `--only c,cpp,java` · `--skip matlab` · `--reps 10` · `--sizes 1000,2000,3000,4000,5000`

You can also run a single language by hand, for example `python src/python/matrix_bench.py 1000,2000 3` or, in MATLAB, `matrix_bench([1000 2000], 3)`.

## Results

<!-- RESULTS:START -->
> **Machine:** Intel(R) Xeon(R) Processor @ 2.10GHz · 1 logical core(s) · 3.9 GB RAM · Linux-6.18.44-fc-v880-x86_64-with-glibc2.39  
> **Run date:** 2026-11-28 10:46 · **Repetitions:** up to 5 per size  
> **Toolchains:** C: gcc (Ubuntu 13.3.0-6ubuntu2~24.04.1) 13.3.0; C++: g++ (Ubuntu 13.3.0-6ubuntu2~24.04.1) 13.3.0; Java: openjdk version "21.0.13.1" 2026-11-17; Python: Python 3.12.3; R: Rscript (R) version 4.3.3 (2024-02-29); MATLAB/Octave: GNU Octave, version 8.4.0; JavaScript: v22.23.5; NumPy: 2.5.4

### Median time in seconds (rows = matrix size, columns = language)

| Size | C | C++ | Java | R (loops) | R (vectorized) | Python (loops) | Python (NumPy) | Octave (loops) | Octave (vectorized) | JavaScript |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 1k | 0.00077 | 0.0026 | 0.0015 | 0.0520 | 0.0120 | 0.0295 | 0.0013 | 1.746 | 0.0015 | 0.0022 |
| 2k | 0.0044 | 0.0122 | 0.0168 | 0.2330 | 0.1060 | 0.1346 | 0.0054 | 7.196 | 0.0058 | 0.0164 |
| 3k | 0.0269 | 0.0370 | 0.0563 | 0.4950 | 0.1900 | 0.3394 | 0.0079 | 16.44 | 0.0424 | 0.0262 |
| 4k | 0.0500 | 0.0760 | 0.0841 | 0.8430 | 0.3450 | 0.6558 | 0.0141 | 27.27 | 0.0725 | 0.0512 |
| 5k | 0.0773 | 0.0994 | 0.1331 | 1.306 | 0.4820 | 1.116 | 0.0243 | 43.79 | 0.1219 | 0.0819 |

### Run-to-run spread (±1 standard deviation, seconds)

| Size | C | C++ | Java | R (loops) | R (vectorized) | Python (loops) | Python (NumPy) | Octave (loops) | Octave (vectorized) | JavaScript |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 1k | ±0.0012 | ±0.00005 | ±0.0015 | ±0.0121 | ±0.0025 | ±0.0041 | ±0.0011 | ±0.0172 | ±0.00097 | ±0.00063 |
| 2k | ±0.0135 | ±0.0015 | ±0.0033 | ±0.0229 | ±0.0222 | ±0.0095 | ±0.00066 | ±0.1343 | ±0.0024 | ±0.0068 |
| 3k | ±0.0051 | ±0.00088 | ±0.0295 | ±0.0204 | ±0.0234 | ±0.0473 | ±0.00041 | ±0.2460 | ±0.0024 | ±0.0033 |
| 4k | ±0.0066 | ±0.0109 | ±0.0146 | ±0.0252 | ±0.0497 | ±0.0244 | ±0.00049 | ±1.140 | ±0.00057 | ±0.0068 |
| 5k | ±0.0057 | ±0.0077 | ±0.0333 | ±0.1314 | ±0.0687 | ±0.0901 | ±0.0082 | ±0.1116 | ±0.0030 | ±0.0164 |

### Leaderboard at 5k × 5k

| Rank | Language | Median (s) | Slower than fastest | ns per element | Growth 1k→5k (ideal 25×) |
|---:|---|---:|---:|---:|---:|
| 1 | Python (NumPy) | 0.0243 | — | 1.0 | 18.9× |
| 2 | C | 0.0773 | 3.2× | 3.1 | 100.4× |
| 3 | JavaScript | 0.0819 | 3.4× | 3.3 | 36.7× |
| 4 | C++ | 0.0994 | 4.1× | 4.0 | 38.0× |
| 5 | Octave (vectorized) | 0.1219 | 5.0× | 4.9 | 80.4× |
| 6 | Java | 0.1331 | 5.5× | 5.3 | 86.0× |
| 7 | R (vectorized) | 0.4820 | 19.9× | 19.3 | 40.2× |
| 8 | Python (loops) | 1.116 | 46.0× | 44.6 | 37.8× |
| 9 | R (loops) | 1.306 | 53.8× | 52.2 | 25.1× |
| 10 | Octave (loops) | 43.79 | 1,805.6× | 1751.8 | 25.1× |

### What the data says

- **Fastest at 5k:** Python (NumPy) (0.0243 s). **Slowest:** Octave (loops) (43.79 s), 1,806× slower.
- **Python:** the vectorised version is 46.0× faster than hand-written loops at 5k.
- **Octave:** the vectorised version is 359.4× faster than hand-written loops at 5k.
- **R:** the vectorised version is 2.7× faster than hand-written loops at 5k.
- **Noisy at the largest size (std dev > 25 % of the median):** Java, Python (NumPy) — treat small differences with caution; the min–max band in the charts shows the spread.

<!-- RESULTS:END -->

### Charts

| | |
|---|---|
| ![Zoom on fast languages](results/charts/time_vs_size_linear_fast.png) | ![Leaderboard](results/charts/leaderboard.png) |
| ![Cost per element](results/charts/cost_per_element.png) | |

* **Time vs size (log scale)**: all languages in one picture. A log axis is needed because the slowest and fastest can differ by several orders of magnitude.
* **Zoom, linear scale**: the fast group only, so you can see real gaps that the log chart visually compresses.
* **Leaderboard**: the final ranking at the largest size.
* **Cost per element**: time ÷ N². Creating a matrix is O(N²) work, so a perfect implementation is a flat line. Bumps show cache effects, memory allocation, garbage collection or JIT behaviour.

Raw data: [`results/raw.csv`](results/raw.csv) (every single run) · [`results/summary.csv`](results/summary.csv) · [`results/RESULTS.md`](results/RESULTS.md).

## How each language does it

| Language | Data structure | Loop order | Timer |
|---|---|---|---|
| C | one contiguous `malloc`'d `double[N*N]` | row-major | `clock_gettime` (monotonic) / `QueryPerformanceCounter` |
| C++ | `vector<vector<double>>` | row-major | `steady_clock` |
| Java | `double[N][N]` | row-major | `System.nanoTime` |
| Python (loops) | list of lists of `int` | row-major | `perf_counter` (GC paused while timing) |
| Python (NumPy) | `np.add.outer(arange, arange)`, `float64` | n/a | `perf_counter` |
| R (loops) | `matrix(0, n, n)` | column-major | `proc.time()` (1 ms resolution) |
| R (vectorised) | `outer(v, v, "+")` | n/a | `proc.time()` |
| MATLAB (loops) | `zeros(n, n)` | column-major | `tic` / `toc` |
| MATLAB (vectorised) | `(0:n-1)' + (0:n-1)` | n/a | `tic` / `toc` |
| JavaScript | array of `Float64Array` rows | row-major | `process.hrtime.bigint` |

Python's pure loops store boxed integers while the others store raw doubles. That is part of what makes pure Python expensive, and it's intentional: it's what Python really does.

## Project layout

```
MatrixBench/
├── run_benchmarks.py     builds + runs everything, validates, writes results/raw.csv
├── make_report.py        raw.csv -> summary, tables, charts, README
├── src/
│   ├── c/  cpp/  java/  python/  r/  matlab/  javascript/
├── results/
│   ├── raw.csv  summary.csv  system.json  RESULTS.md
│   └── charts/*.png
└── requirements.txt
```

## Adding another language

Write a program that takes `<sizes,comma,separated> <reps>` and prints one line per timed run:

```
RESULT,<Language>,<loops|vectorized>,<n>,<run>,<seconds>,<checksum>
```

where `checksum` is the sum of all matrix elements (it must equal `n*n*(n-1)`). Add a builder to `LANGS` in `run_benchmarks.py`, and the report picks it up automatically.

## Caveats

* This measures **creating and filling** a matrix, i.e. memory allocation + a simple loop. It says little about matrix *multiplication*, where optimised libraries (BLAS, MATLAB, NumPy) dominate.
* Results depend on your CPU, RAM speed, OS and compiler flags. Compare languages **within one run on one machine**, not across machines.
* **A large part of the time at big sizes is the operating system, not the loop.** A 5k × 5k matrix of doubles is 200 MB, and every fresh allocation makes the OS hand over new memory pages (page faults). In a test on the machine used for the committed results, filling a *fresh* 5k × 5k C buffer took 0.077 s, but re-filling the *same* buffer took only 0.028 s, so roughly two thirds of C's time was page-faulting. This is why the cost-per-element chart rises for C between 1k and 3k (at 1k the allocator reuses memory it already has), and why C can lose to NumPy, which is likely helped by how it requests large allocations from the OS (not verified here). The task is "allocate + fill", so this cost is rightly included. It just means "fastest loop" and "fastest result" are not the same thing.
* Run on an idle machine, plugged in, and close other programs. Check the std-dev table before trusting small differences.

## License

MIT. See `LICENSE`.
