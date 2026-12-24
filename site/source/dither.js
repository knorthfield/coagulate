// Dithered scenes in one colour. The page animates them, and make-images.mjs makes the still images.
// A scene gives the light (0 to 1) at a place and a time. y goes from -1 to 1, and x has the same scale.

const BAYER = [0, 32, 8, 40, 2, 34, 10, 42, 48, 16, 56, 24, 50, 18, 58, 26, 12, 44, 4, 36, 14, 46, 6, 38, 60, 28, 52, 20, 62, 30, 54, 22,
    3, 35, 11, 43, 1, 33, 9, 41, 51, 19, 59, 27, 49, 17, 57, 25, 15, 47, 7, 39, 13, 45, 5, 37, 63, 31, 55, 23, 61, 29, 53, 21];

const clamp = (n, low = 0, high = 1) => Math.min(high, Math.max(low, n));
const smooth = (from, to, n) => { const s = clamp((n - from) / (to - from)); return s * s * (3 - 2 * s); };
const random = (n) => { const s = Math.sin(n * 127.1 + 11.7) * 43758.5453; return s - Math.floor(s); };

// Blood cells that drift to the right. Each is a disc with a hollow centre, seen at an angle.
const CELLS = Array.from({ length: 34 }, (_, i) => ({
    x: random(i) * 9, y: random(i + 50) * 2.3 - 1.15, size: 0.13 + random(i + 100) * 0.26, speed: 0.1 + random(i + 150) * 0.16,
    turn: random(i + 200) * 6.3, spin: random(i + 250) * 0.8 - 0.4,
})).sort((a, b) => a.size - b.size);

function cells(t) {
    const placed = CELLS.map((c) => {
        const angle = c.turn + t * c.spin;
        return { ...c, x: ((c.x + t * c.speed) % 9) - 4.5, y: c.y + Math.sin(t * 0.5 + c.turn) * 0.05, cos: Math.cos(angle), sin: Math.sin(angle), flat: 0.45 + 0.5 * Math.abs(Math.cos(angle * 0.7)) };
    });
    return (x, y) => {
        let light = 0;
        for (const c of placed) {
            const dx = (x - c.x) / c.size, dy = (y - c.y) / c.size;
            if (dx * dx + dy * dy > 1) continue;
            const u = dx * c.cos + dy * c.sin, v = (dy * c.cos - dx * c.sin) / c.flat, r = Math.hypot(u, v);
            if (r > 1) continue;
            // The slope of the surface: up to the ring at 0.62, then down to the edge.
            const slope = r < 0.62 ? -Math.sin((r / 0.62) * Math.PI) * 0.75 : ((r - 0.62) / 0.38) ** 1.5 * 1.5;
            const facing = (-(dx * 0.6 + dy * 0.8) / (r || 1)) * slope;
            light = clamp(0.4 + facing * 0.55 - smooth(0.88, 1, r) * 0.3) * (0.35 + c.size * 1.9);
        }
        return light;
    };
}

// One cell that turns: a solid of revolution around the axis (nx, ny, nz), drawn with sphere tracing.
function cell(t) {
    const tilt = 0.75 + Math.sin(t * 0.6) * 0.6, turn = t * 0.5;
    const nx = Math.sin(tilt) * Math.cos(turn), ny = Math.sin(tilt) * Math.sin(turn), nz = Math.cos(tilt);
    const distance = (x, y, z) => {
        const up = x * nx + y * ny + z * nz, r = Math.sqrt(Math.max(0, x * x + y * y + z * z - up * up));
        const ring = Math.hypot(r - 0.6, up) - 0.21;
        const plate = Math.max(r - 0.6, Math.abs(up) - 0.07);
        const h = clamp(0.5 + (0.5 * (plate - ring)) / 0.22);
        return plate + (ring - plate) * h - 0.22 * h * (1 - h);
    };
    return (x, y) => {
        if (Math.hypot(x, y) > 0.9) return 0;
        let z = -1.1;
        for (let i = 0; i < 56; i++) {
            const d = distance(x, y, z);
            if (d < 0.006) {
                const e = 0.012, dx = distance(x + e, y, z) - d, dy = distance(x, y + e, z) - d, dz = distance(x, y, z + e) - d;
                const size = Math.hypot(dx, dy, dz) || 1;
                return clamp(0.06 + 0.94 * Math.max(0, (-dx * 0.55 - dy * 0.7 - dz * 0.46) / size) ** 1.3);
            }
            z += d * 0.85;
            if (z > 1.1) break;
        }
        return 0;
    };
}

// A drop falls on a dark surface and makes rings.
function drop(t) {
    const time = t % 3.6, fall = 0.9, age = time - fall;
    const dropY = -1.25 + (time / fall) ** 2 * 1.65;
    return (x, y) => {
        if (age < 0) {
            const dy = y - dropY, width = dy > 0 ? Math.sqrt(Math.max(0, 0.017 - dy * dy)) : 0.13 * (1 - clamp(-dy / 0.4)) ** 1.15;
            if (dy > -0.4 && Math.abs(x) < width) return clamp(0.55 - (x / width) * 0.55 + (Math.abs(x + width * 0.4) < 0.02 ? 0.4 : 0));
        }
        if (y < -0.25) return 0;
        const depth = 1 / (y + 0.55), px = x * depth * 0.95, pz = (depth - 1.05) * 1.7, r = Math.hypot(px, pz);
        const edge = smooth(-0.25, 0.15, y);
        const since = age < 0 ? age + 3.6 : age;
        const front = since * 0.95, fade = Math.exp(-since * 0.75) * smooth(front + 0.1, front - 0.12, r);
        const wave = Math.cos((r - front) * 17) * fade * clamp(1.4 - r * 0.45);
        return edge * clamp(0.1 + 0.12 * y + wave * 0.85);
    };
}

// The threads of a clot grow from point to point.
const POINTS = Array.from({ length: 46 }, (_, i) => [((i * 0.618034) % 1) * 5 - 2.5, ((i + 0.5) / 46) * 2.4 - 1.2 + (random(i) - 0.5) * 0.3]);
const THREADS = POINTS.flatMap(([ax, ay], i) => POINTS.map(([bx, by], j) => ({ ax, ay, bx, by, j, size: Math.hypot(ax - bx, ay - by) }))
    .filter((p) => p.j > i && p.size < 0.75).map((p, k) => ({ ...p, start: random(i * 7 + k) * 5 })));

function net(t) {
    const time = t % 14, fade = 1 - smooth(12.5, 14, time);
    const threads = THREADS.map((p) => ({ ...p, grown: smooth(p.start, p.start + 2.5, time) })).filter((p) => p.grown > 0);
    // A row of points shares the threads that are near it.
    let row = NaN, near = [];
    return (x, y) => {
        if (y !== row) {
            row = y;
            near = threads.filter((p) => y > Math.min(p.ay, p.by) - 0.17 && y < Math.max(p.ay, p.by) + 0.17);
        }
        let light = 0;
        for (const p of near) {
            if (x < Math.min(p.ax, p.bx) - 0.17 || x > Math.max(p.ax, p.bx) + 0.17) continue;
            const vx = p.bx - p.ax, vy = p.by - p.ay;
            const along = clamp(((x - p.ax) * vx + (y - p.ay) * vy) / (p.size * p.size), 0, p.grown);
            const bend = Math.sin(along * Math.PI) * 0.05 * Math.sin(t * 0.8 + p.start * 3);
            const away = Math.hypot(x - p.ax - vx * along + (vy / p.size) * bend, y - p.ay - vy * along - (vx / p.size) * bend);
            light = Math.max(light, 1 - away / 0.03, 0.2 - away * 1.6);
        }
        return clamp(light) * fade;
    };
}

// A drop in a race that takes `seconds`. At the end it has made `share` of the way, and the winner (1) makes a pool.
function drip(t, { share, seconds, seed }) {
    const top = -0.93, head = top + 0.05 + Math.min(t / seconds, 1) * share * 1.8;
    const pool = share === 1 ? 0.3 * smooth(seconds, seconds + 0.7, t) : 0;
    const bead = top + ((t * 0.3 + seed * 0.37) % 1) * (head - top);
    return (x, y) => {
        if (y > head + 0.075) return 0;
        const path = (Math.sin(y * 5 + seed * 2) * 0.03 + Math.sin(y * 11 + seed * 5) * 0.012) * smooth(-0.95, -0.6, y);
        let size = 0.15 * Math.exp((top - y) * 16);
        if (y > head) size += Math.sqrt(Math.max(0, 0.075 ** 2 - (y - head) ** 2));
        else size += 0.032 + 0.008 * Math.sin(y * 19 + seed) + 0.049 * Math.exp((y - head) * 11) + 0.02 * Math.exp(-(((y - bead) / 0.035) ** 2));
        size += pool * Math.exp((y - 1) * 22);
        if (y < top) return 1;
        const side = (x - path) / size;
        return Math.abs(side) > 1 ? 0 : 1 - 0.72 * smooth(-0.1, 1, side);
    };
}

export const scenes = { cells, cell, drop, net, drip };

/** Fill `pixels` (one byte for each point) with 1 where the ink is. Only the scene "drip" has options. */
export function dither(scene, t, width, height, pixels, options) {
    const light = scenes[scene](t, options);
    for (let row = 0, at = 0; row < height; row++) {
        for (let column = 0; column < width; column++, at++) {
            const value = light(((column + 0.5) * 2 - width) / height, ((row + 0.5) * 2) / height - 1);
            pixels[at] = value > (BAYER[(row % 8) * 8 + (column % 8)] + 0.5) / 64 ? 1 : 0;
        }
    }
}
