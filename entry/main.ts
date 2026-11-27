// World News, 26 November 2026 — entry point.
//
// The front page is rendered ahead of time by dev/build.py and stored in
// this repository as entry.png. When the harness runs this program, the
// image is copied to the output directory the judge reads from.
import { copyFileSync, existsSync, mkdirSync, statSync } from "node:fs";
import { join } from "node:path";

const OUTPUT_DIR = process.env.MAKEFUN_OUTPUT_DIR ?? "/output";
const SOURCE_IMAGE = join(import.meta.dirname, "entry.png");
const TARGET_IMAGE = join(OUTPUT_DIR, "entry.png");

if (!existsSync(SOURCE_IMAGE)) {
  throw new Error(`entry image missing: ${SOURCE_IMAGE}`);
}

mkdirSync(OUTPUT_DIR, { recursive: true });
copyFileSync(SOURCE_IMAGE, TARGET_IMAGE);
console.log(`wrote ${TARGET_IMAGE} (${statSync(TARGET_IMAGE).size} bytes)`);
