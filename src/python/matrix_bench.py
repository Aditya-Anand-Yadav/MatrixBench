"""
MatrixBench - Python implementation
Usage: python matrix_bench.py <sizes,comma,separated> <reps>

Two variants are measured, because "Python" means two very different things:

  loops       pure-Python nested loops over a list of lists (what the other
              languages do: same algorithm, same work)
  vectorized  NumPy: np.add.outer(arange, arange), the idiomatic way

Timed region = allocate + fill. The checksum is computed after the timer stops.
"""
import gc
import sys
import time


def fill_loops(n):
    m = [[0] * n for _ in range(n)]
    for i in range(n):
        row = m[i]
        for j in range(n):
            row[j] = i + j
    return m


def checksum_loops(m):
    return float(sum(map(sum, m)))


def main():
    sizes = [int(s) for s in (sys.argv[1] if len(sys.argv) > 1 else "1000,2000,3000,4000,5000").split(",")]
    reps = int(sys.argv[2]) if len(sys.argv) > 2 else 5

    variants = [("loops", fill_loops, checksum_loops)]
    try:
        import numpy as np

        def fill_numpy(n):
            v = np.arange(n, dtype=np.float64)
            return np.add.outer(v, v)

        variants.append(("vectorized", fill_numpy, lambda m: float(m.sum())))
    except ImportError:
        print("# numpy not installed - skipping the NumPy variant", file=sys.stderr)

    for name, fill, chk in variants:
        fill(300)  # warm-up (untimed)
        for n in sizes:
            for r in range(1, reps + 1):
                gc.collect()
                gc.disable()
                t0 = time.perf_counter()
                m = fill(n)
                t1 = time.perf_counter()
                gc.enable()
                s = chk(m)
                del m
                print(f"RESULT,Python,{name},{n},{r},{t1 - t0:.9f},{s:.0f}", flush=True)


if __name__ == "__main__":
    main()
