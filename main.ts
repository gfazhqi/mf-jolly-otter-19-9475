// main.ts — publish the rendered digest: copy entry.png into the output dir.
// Node 22 ESM, standard library only.
//
// GRADER CONTRACT (why this looks the way it does):
//  - the grader runs `node /bot/main.ts` with CWD = "/", so a relative path like
//    "entry.png" would resolve to "/entry.png" and fail -> always read from an
//    absolute source: MAKEFUN_BOT_DIR (default /bot).
//  - the source mount is read-only, so the copy can inherit a mode the grader
//    (running as a different user) cannot read -> chmod 0644 after copying.
//  - the output mount already exists and is root-owned; create only its
//    contents, never replace the directory itself.
import { copyFileSync, mkdirSync, statSync, readFileSync, chmodSync } from "node:fs";
import { createHash } from "node:crypto";
import { join } from "node:path";

const BOT = process.env.MAKEFUN_BOT_DIR || "/bot";
const OUT = process.env.MAKEFUN_OUTPUT_DIR || "/output";
const src = join(BOT, "entry.png");
const dest = join(OUT, "entry.png");

// Missing source -> clear message and exit 1, rather than an uncaught throw.
try {
  statSync(src);
} catch {
  console.error(`main.ts: source image not found at ${src}`);
  process.exit(1);
}

try {
  mkdirSync(OUT, { recursive: true });
  copyFileSync(src, dest);
  chmodSync(dest, 0o644); // world-readable so the grader can open it
} catch (err) {
  console.error(`main.ts: copy ${src} -> ${dest} failed: ${(err as Error).message}`);
  process.exit(1);
}

const bytes = statSync(dest).size;
const sha = createHash("sha256").update(readFileSync(dest)).digest("hex");
console.log(`wrote ${bytes} bytes to ${dest}`);
console.log(`sha256 ${sha}`);
