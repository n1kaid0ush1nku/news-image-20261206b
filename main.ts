// main.ts — entrypoint for news-image-20261206b.
//
// Writes the front-page image (entry.png, drawn by render_poster.py and
// shipped in this repository) to $MAKEFUN_OUTPUT_DIR/entry.png, after
// checking it is a complete PNG inside the competition caps
// (at most 1024x1024 px, at most 1 MiB). Node 22, stdlib only, no
// network, deterministic: the same bytes go out on every run.

import { copyFileSync, mkdirSync, readFileSync, statSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const PNG_MAGIC = [0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a];
const MAX_BYTES = 1_048_576;
const MAX_SIDE = 1024;

function die(msg: string): never {
  console.error(`main.ts: ${msg}`);
  process.exit(1);
}

function crc32(buf: Buffer, from: number, to: number): number {
  // Table built once, lazily, from the reflected polynomial.
  let table: number[] | undefined = (crc32 as any)._t;
  if (!table) {
    table = [];
    for (let n = 0; n < 256; n++) {
      let c = n;
      for (let k = 0; k < 8; k++) c = c & 1 ? 0xedb88320 ^ (c >>> 1) : c >>> 1;
      table.push(c >>> 0);
    }
    (crc32 as any)._t = table;
  }
  let c = 0xffffffff;
  for (let i = from; i < to; i++) c = table[(c ^ buf[i]) & 0xff] ^ (c >>> 8);
  return (c ^ 0xffffffff) >>> 0;
}

const here = dirname(fileURLToPath(import.meta.url));
const src = join(here, "entry.png");
const outDir = process.env.MAKEFUN_OUTPUT_DIR ?? "./out";

let png: Buffer;
try {
  png = readFileSync(src);
} catch {
  die(`cannot read ${src}`);
}
if (png.length > MAX_BYTES) die(`entry.png is ${png.length} bytes, over 1 MiB`);
for (let i = 0; i < 8; i++) {
  if (png[i] !== PNG_MAGIC[i]) die("entry.png is not a PNG (bad signature)");
}

// Walk the chunks: check CRCs, read IHDR dimensions, require IEND last.
let off = 8;
let width = 0;
let height = 0;
let sawIhdr = false;
let sawIend = false;
while (off + 8 <= png.length) {
  const len = png.readUInt32BE(off);
  const type = png.toString("latin1", off + 4, off + 8);
  const data = off + 8;
  const end = data + len;
  if (end + 4 > png.length) die(`chunk ${type} runs past the end of the file`);
  if (png.readUInt32BE(end) !== crc32(png, off + 4, end)) {
    die(`chunk ${type} has a bad CRC`);
  }
  if (type === "IHDR") {
    if (len !== 13) die("IHDR has the wrong length");
    width = png.readUInt32BE(data);
    height = png.readUInt32BE(data + 4);
    sawIhdr = true;
  }
  if (type === "IEND") {
    sawIend = true;
    if (end + 4 !== png.length) die("trailing bytes after IEND");
    break;
  }
  off = end + 4;
}
if (!sawIhdr) die("no IHDR chunk");
if (!sawIend) die("no IEND chunk");
if (width <= 0 || height <= 0) die(`impossible dimensions ${width}x${height}`);
if (width > MAX_SIDE || height > MAX_SIDE) {
  die(`image is ${width}x${height}, over 1024x1024`);
}

mkdirSync(outDir, { recursive: true });
const target = join(outDir, "entry.png");
copyFileSync(src, target);
if (statSync(target).size !== png.length) die("short write to output");
console.log(`wrote ${target} (${width}x${height}, ${png.length} bytes)`);
