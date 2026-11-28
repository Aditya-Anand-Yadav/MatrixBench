// MatrixBench - C++ implementation
// Usage: matrix_bench <sizes,comma,separated> <reps>
//
// Timed region: build an N x N std::vector<std::vector<double>> and fill it
// with m[i][j] = i + j using nested loops. Checksum is computed after the
// timer stops (validation + prevents dead-code elimination).
#include <chrono>
#include <cstdio>
#include <cstdlib>
#include <sstream>
#include <string>
#include <vector>

#ifdef _MSC_VER
  #define NOINLINE __declspec(noinline)
#else
  #define NOINLINE __attribute__((noinline))
#endif

using Matrix = std::vector<std::vector<double>>;

static NOINLINE Matrix fill_matrix(int n) {
    Matrix m(n, std::vector<double>(n));
    for (int i = 0; i < n; i++)
        for (int j = 0; j < n; j++)
            m[i][j] = static_cast<double>(i + j);
    return m;
}

static NOINLINE double checksum(const Matrix &m) {
    double s = 0.0;
    for (const auto &row : m)
        for (double v : row) s += v;
    return s;
}

int main(int argc, char **argv) {
    std::string size_arg = argc > 1 ? argv[1] : "1000,2000,3000,4000,5000";
    int reps = argc > 2 ? std::atoi(argv[2]) : 5;

    {   // warm-up (untimed)
        Matrix w = fill_matrix(1000);
        volatile double sink = checksum(w);
        (void)sink;
    }

    std::stringstream ss(size_arg);
    std::string tok;
    while (std::getline(ss, tok, ',')) {
        int n = std::atoi(tok.c_str());
        for (int r = 1; r <= reps; r++) {
            auto t0 = std::chrono::steady_clock::now();
            Matrix m = fill_matrix(n);
            auto t1 = std::chrono::steady_clock::now();
            double s = checksum(m);
            double secs = std::chrono::duration<double>(t1 - t0).count();
            std::printf("RESULT,C++,loops,%d,%d,%.9f,%.0f\n", n, r, secs, s);
            std::fflush(stdout);
        }
    }
    return 0;
}
