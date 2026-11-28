# MatrixBench - R implementation
# Usage: Rscript matrix_bench.R <sizes,comma,separated> <reps>
#
# Two variants:
#   loops       nested for-loops on a pre-allocated matrix (same work as the others)
#   vectorized  outer(), the idiomatic way
# Loops run column-major (j outer, i inner) because R stores matrices by column.

args  <- commandArgs(trailingOnly = TRUE)
sizes <- as.integer(strsplit(if (length(args) > 0) args[1] else "1000,2000,3000,4000,5000", ",")[[1]])
reps  <- if (length(args) > 1) as.integer(args[2]) else 5L

fill_loops <- function(n) {
  m <- matrix(0, n, n)
  for (j in seq_len(n)) {
    for (i in seq_len(n)) {
      m[i, j] <- i + j - 2          # 0-based i + j, so every language fills identical values
    }
  }
  m
}

fill_vectorized <- function(n) {
  v <- as.numeric(0:(n - 1))
  outer(v, v, "+")
}

variants <- list(loops = fill_loops, vectorized = fill_vectorized)

for (name in names(variants)) {
  fill <- variants[[name]]
  invisible(fill(300L))             # warm-up (untimed): lets R's bytecode compiler kick in
  for (n in sizes) {
    for (r in seq_len(reps)) {
      invisible(gc())
      t0 <- proc.time()[["elapsed"]]
      m  <- fill(n)
      t1 <- proc.time()[["elapsed"]]
      s  <- sum(m)
      cat(sprintf("RESULT,R,%s,%d,%d,%.9f,%.0f\n", name, n, r, t1 - t0, s))
      flush(stdout())
      rm(m)
    }
  }
}
