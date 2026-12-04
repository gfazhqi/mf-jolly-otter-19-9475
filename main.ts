// main.ts — copy entry.png into the output directory and report bytes written.
// Node 22 ESM, standard library only.
import { copyFileSync, mkdirSync, statSync, readFileSync } from "node:fs";
import { createHash } from "node:crypto";
import { join, resolve } from "node:path";

const SRC = "entry.png";
const outDir = process.env.MAKEFUN_OUTPUT_DIR || "/output";
const dest = join(outDir, "entry.png");

// Fail clearly if the source image is missing (don't let copyFileSync's ENOENT leak).
try {
  statSync(SRC);
} catch {
  console.error(`main.ts: entry.png not found at ${resolve(SRC)} — run make_entry.py first`);
  process.exit(1);
}

try {
  mkdirSync(outDir, { recursive: true });
  copyFileSync(SRC, dest);
} catch (err) {
  console.error(`main.ts: failed to copy ${SRC} -> ${dest}: ${err.message}`);
  process.exit(1);
}

const bytes = statSync(dest).size;
const sha = createHash("sha256").update(readFileSync(dest)).digest("hex");
console.log(`wrote ${bytes} bytes to ${dest}`);
console.log(`sha256 ${sha}`);

