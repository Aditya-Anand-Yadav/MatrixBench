/*
 * MatrixBench - C implementation
 * Usage: matrix_bench <sizes,comma,separated> <reps>
 *
 * Timed region: allocate an N x N matrix of doubles and fill it with
 * m[i][j] = i + j using nested loops (row-major order).
 * The checksum is computed AFTER the timer stops. It validates the result
 * and stops the compiler from optimising the fill away.
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#ifdef _WIN32
  #include <windows.h>
  static double now(void) {
      LARGE_INTEGER f, c;
      QueryPerformanceFrequency(&f);
      QueryPerformanceCounter(&c);
      return (double)c.QuadPart / (double)f.QuadPart;
  }
  #define NOINLINE __declspec(noinline)
#else
  #include <time.h>
  static double now(void) {
      struct timespec ts;
      clock_gettime(CLOCK_MONOTONIC, &ts);
      return (double)ts.tv_sec + (double)ts.tv_nsec * 1e-9;
  }
  #define NOINLINE __attribute__((noinline))
#endif

static NOINLINE double *fill_matrix(int n) {
    double *m = (double *)malloc((size_t)n * (size_t)n * sizeof(double));
    if (!m) { fprintf(stderr, "out of memory for n=%d\n", n); exit(1); }
    for (int i = 0; i < n; i++)
        for (int j = 0; j < n; j++)
            m[(size_t)i * n + j] = (double)(i + j);
    return m;
}

static NOINLINE double checksum(const double *m, int n) {
    double s = 0.0;
    size_t total = (size_t)n * (size_t)n;
    for (size_t k = 0; k < total; k++) s += m[k];
    return s;
}

int main(int argc, char **argv) {
    const char *size_arg = argc > 1 ? argv[1] : "1000,2000,3000,4000,5000";
    int reps = argc > 2 ? atoi(argv[2]) : 5;

    /* warm-up (untimed): touches the allocator and code paths */
    { double *w = fill_matrix(1000); volatile double sink = checksum(w, 1000); (void)sink; free(w); }

    char buf[256];
    strncpy(buf, size_arg, sizeof(buf) - 1);
    buf[sizeof(buf) - 1] = '\0';

    for (char *tok = strtok(buf, ","); tok; tok = strtok(NULL, ",")) {
        int n = atoi(tok);
        for (int r = 1; r <= reps; r++) {
            double t0 = now();
            double *m = fill_matrix(n);
            double t1 = now();
            double s = checksum(m, n);
            free(m);
            printf("RESULT,C,loops,%d,%d,%.9f,%.0f\n", n, r, t1 - t0, s);
            fflush(stdout);
        }
    }
    return 0;
}
