/*
 * MatrixBench - Java implementation
 * Usage: java MatrixBench <sizes,comma,separated> <reps>
 *
 * Timed region: allocate a double[n][n] and fill it with m[i][j] = i + j.
 * The JVM is warmed up first (untimed) so the JIT has compiled the loop;
 * otherwise the first measurement mostly times the interpreter.
 */
public class MatrixBench {

    static double[][] fillMatrix(int n) {
        double[][] m = new double[n][n];
        for (int i = 0; i < n; i++) {
            double[] row = m[i];
            for (int j = 0; j < n; j++) {
                row[j] = i + j;
            }
        }
        return m;
    }

    static double checksum(double[][] m) {
        double s = 0.0;
        for (double[] row : m) for (double v : row) s += v;
        return s;
    }

    public static void main(String[] args) {
        String sizeArg = args.length > 0 ? args[0] : "1000,2000,3000,4000,5000";
        int reps = args.length > 1 ? Integer.parseInt(args[1]) : 5;

        double sink = 0;
        for (int w = 0; w < 5; w++) sink += checksum(fillMatrix(1000)); // warm-up
        if (sink < 0) System.out.println(sink); // never true; keeps sink alive

        for (String tok : sizeArg.split(",")) {
            int n = Integer.parseInt(tok.trim());
            for (int r = 1; r <= reps; r++) {
                long t0 = System.nanoTime();
                double[][] m = fillMatrix(n);
                long t1 = System.nanoTime();
                double s = checksum(m);
                System.out.printf(java.util.Locale.ROOT,
                    "RESULT,Java,loops,%d,%d,%.9f,%.0f%n", n, r, (t1 - t0) / 1e9, s);
                System.out.flush();
            }
        }
    }
}
