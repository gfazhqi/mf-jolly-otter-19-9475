// main.ts — copy entry.png into the output directory and report bytes written.
// Node 22 ESM, standard library only.
//
// GRADER CONTRACT:
//  - grader runs `node /bot/main.ts` with CWD = "/", not /bot, so a relative
//    "entry.png" does NOT resolve -> read from MAKEFUN_BOT_DIR (default /bot).
//  - /bot is mounted read-only (0455/0444) so the copy inherits a mode the
//    grader (a different user) cannot read -> chmod 0644 after copying.
//  - /output is a root-owned mount; write only INSIDE it, never replace it.
import { copyFileSync, mkdirSync, statSync, readFileSync, chmodSync } from "node:fs";
import { createHash } from "node:crypto";
import { join } from "node:path";

const BOT = process.env.MAKEFUN_BOT_DIR || "/bot";
const outDir = process.env.MAKEFUN_OUTPUT_DIR || "/output";
const src = join(BOT, "entry.png");
const dest = join(outDir, "entry.png");

// Fail loudly (nonzero exit) if the source is missing, rather than throwing raw.
try {
  statSync(src);
} catch {
  console.error(`main.ts: source image not found at ${src}`);
  process.exit(1);
}

try {
  mkdirSync(outDir, { recursive: true });
  copyFileSync(src, dest);
  chmodSync(dest, 0o644); // grader reads as another user -> must be world-readable
} catch (err) {
  console.error(`main.ts: copy ${src} -> ${dest} failed: ${(err as Error).message}`);
  process.exit(1);
}

const bytes = statSync(dest).size;
const sha = createHash("sha256").update(readFileSync(dest)).digest("hex");
console.log(`wrote ${bytes} bytes to ${dest}`);
console.log(`sha256 ${sha}`);
