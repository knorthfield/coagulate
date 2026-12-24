// Make the still images of the demo from the scenes in source/dither.js: node make-images.mjs
import { writeFileSync, mkdirSync } from "node:fs";
import { crc32, deflateSync } from "node:zlib";
import { dither } from "./source/dither.js";

const IMAGES = [["cells", 6, 480, 200], ["cell", 1.6, 200, 200], ["drop", 1.9, 320, 200], ["net", 9, 320, 200]];
const SCALE = 3;

function chunk(type, data) {
    const body = Buffer.concat([Buffer.from(type), data]);
    const size = Buffer.alloc(4), check = Buffer.alloc(4);
    size.writeUInt32BE(data.length);
    check.writeUInt32BE(crc32(body));
    return Buffer.concat([size, body, check]);
}

mkdirSync("source/images", { recursive: true });
for (const [scene, time, width, height] of IMAGES) {
    const pixels = new Uint8Array(width * height);
    dither(scene, time, width, height, pixels);
    // A PNG with a palette of two colours and 1 bit for each point.
    const bytes = Math.ceil((width * SCALE) / 8), rows = Buffer.alloc((bytes + 1) * height * SCALE);
    for (let y = 0; y < height * SCALE; y++) {
        for (let x = 0; x < width * SCALE; x++) {
            if (pixels[Math.floor(y / SCALE) * width + Math.floor(x / SCALE)]) rows[y * (bytes + 1) + 1 + (x >> 3)] |= 128 >> (x & 7);
        }
    }
    const header = Buffer.alloc(13);
    header.writeUInt32BE(width * SCALE, 0);
    header.writeUInt32BE(height * SCALE, 4);
    header.set([1, 3, 0, 0, 0], 8);
    const file = Buffer.concat([Buffer.from([137, 80, 78, 71, 13, 10, 26, 10]), chunk("IHDR", header),
        chunk("PLTE", Buffer.from([10, 10, 10, 232, 228, 220])), chunk("IDAT", deflateSync(rows, { level: 9 })), chunk("IEND", Buffer.alloc(0))]);
    writeFileSync(`source/images/${scene}.png`, file);
    console.log(`${scene}.png`, file.length);
}
