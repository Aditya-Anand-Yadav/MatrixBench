// MatrixBench - JavaScript (Node.js) implementation
// Usage: node matrix_bench.js <sizes,comma,separated> <reps>
// Timed region: allocate n Float64Array rows and fill m[i][j] = i + j.
'use strict';

const sizes = (process.argv[2] || '1000,2000,3000,4000,5000').split(',').map(Number);
const reps = parseInt(process.argv[3] || '5', 10);

function fillMatrix(n) {
  const m = new Array(n);
  for (let i = 0; i < n; i++) {
    const row = new Float64Array(n);
    for (let j = 0; j < n; j++) row[j] = i + j;
    m[i] = row;
  }
  return m;
}

function checksum(m) {
  let s = 0;
  for (const row of m) for (let j = 0; j < row.length; j++) s += row[j];
  return s;
}

let sink = 0;
for (let w = 0; w < 5; w++) sink += checksum(fillMatrix(1000)); // warm-up (untimed) so V8's JIT has compiled the loop
if (sink < 0) console.log(sink);

for (const n of sizes) {
  for (let r = 1; r <= reps; r++) {
    const t0 = process.hrtime.bigint();
    const m = fillMatrix(n);
    const t1 = process.hrtime.bigint();
    const s = checksum(m);
    console.log(`RESULT,JavaScript,loops,${n},${r},${(Number(t1 - t0) / 1e9).toFixed(9)},${s.toFixed(0)}`);
  }
}
