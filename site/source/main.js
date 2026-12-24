import { dither } from "./dither.js";

const POINT = 3; // the size of a dither point, in CSS pixels
const FRAME = 1000 / 12;
const INK = [232, 228, 220];

const reduced = matchMedia("(prefers-reduced-motion: reduce)");
const button = document.querySelector("[data-motion]");
const visible = new Set();
let paused = localStorage.getItem("motion") === "paused";

function start(element) {
    const canvas = document.createElement("canvas");
    canvas.setAttribute("aria-hidden", "true");
    const context = canvas.getContext("2d");
    const picture = { scene: element.dataset.scene, canvas, context, image: null, pixels: null };
    new ResizeObserver(([entry]) => {
        const width = Math.max(1, Math.min(480, Math.round(entry.contentRect.width / POINT)));
        const height = Math.max(1, Math.round((width * entry.contentRect.height) / entry.contentRect.width));
        canvas.width = width;
        canvas.height = height;
        picture.image = context.createImageData(width, height);
        picture.pixels = new Uint8Array(width * height);
        draw(picture);
    }).observe(element);
    new IntersectionObserver(([entry]) => (entry.isIntersecting ? visible.add(picture) : visible.delete(picture))).observe(element);
    element.append(canvas);
}

let time = 2;
function draw({ scene, canvas, context, image, pixels }) {
    if (!image) return;
    dither(scene, time, canvas.width, canvas.height, pixels);
    for (let i = 0; i < pixels.length; i++) image.data.set([...INK, pixels[i] * 255], i * 4);
    context.putImageData(image, 0, 0);
}

let last = 0;
function tick(now) {
    if (paused || reduced.matches) return;
    requestAnimationFrame(tick);
    if (now - last < FRAME) return;
    time += Math.min(now - last, 200) / 1000;
    last = now;
    visible.forEach(draw);
}

const elements = document.querySelectorAll("[data-scene]");
if (elements.length && !reduced.matches) {
    elements.forEach(start);
    button.hidden = false;
    button.textContent = paused ? "play" : "pause";
    button.addEventListener("click", () => {
        paused = !paused;
        localStorage.setItem("motion", paused ? "paused" : "on");
        button.textContent = paused ? "play" : "pause";
        if (!paused) requestAnimationFrame(tick);
    });
    requestAnimationFrame(tick);
}
