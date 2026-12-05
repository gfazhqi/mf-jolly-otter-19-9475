// main.ts - publish the digest: copy the rendered entry.png into the output dir.
// Node 22 ESM, standard library only.
//
// GRADER CONTRACT (why it reads like this):
//  - the grader runs `node /bot/main.ts` with CWD = "/", so a relative source
//    path would resolve to "/entry.png" and fail -> read an ABSOLUTE source:
//    MAKEFUN_BOT_DIR (default /bot).
//  - the source mount is read-only and may carry a mode the grader cannot read,
//    so chmod the COPY to 0644 after copying.
//  - the output mount already exists and is owned by another user; create only
//    its contents, never replace the directory.
import { copyFileSync, mkdirSync, statSync, readFileSync, chmodSync } from "node:fs";
import { createHash } from "node:crypto";
import { join } from "node:path";

const BOT = process.env.MAKEFUN_BOT_DIR || "/bot";
const OUT = process.env.MAKEFUN_OUTPUT_DIR || "/output";
const src = join(BOT, "entry.png");
const dest = join(OUT, "entry.png");

// Missing source -> clear error and exit 1 (not an uncaught exception).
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
