# Results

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
