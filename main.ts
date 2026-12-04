// main.ts — copy entry.png into the output directory and report bytes written.
// Node 22 ESM, standard library only.
//
// GRADER CONTRACT (dari problem run_completes):
//  - CWD grader = "/", BUKAN /bot -> jangan path relatif. Pakai MAKEFUN_BOT_DIR.
//  - /bot read-only (0444) -> copyFileSync bawa mode 0444 ke /output; grader butuh 0644.
import { copyFileSync, mkdirSync, statSync, readFileSync, chmodSync } from "node:fs";
import { createHash } from "node:crypto";
import { join } from "node:path";

const BOT = process.env.MAKEFUN_BOT_DIR || "/bot";
const outDir = process.env.MAKEFUN_OUTPUT_DIR || "/output";
const SRC = join(BOT, "entry.png");          // path ABSOLUT, bukan relatif
const dest = join(outDir, "entry.png");

try {
  statSync(SRC);
} catch {
  console.error(`main.ts: entry.png not found at ${SRC}`);
  process.exit(1);
}

try {
  mkdirSync(outDir, { recursive: true });
  copyFileSync(SRC, dest);
  chmodSync(dest, 0o644);                     // grader baca sbg user lain -> wajib 0644
} catch (err) {
  console.error(`main.ts: failed to copy ${SRC} -> ${dest}: ${err.message}`);
  process.exit(1);
}

const bytes = statSync(dest).size;
const sha = createHash("sha256").update(readFileSync(dest)).digest("hex");
console.log(`wrote ${bytes} bytes to ${dest}`);
console.log(`sha256 ${sha}`);

