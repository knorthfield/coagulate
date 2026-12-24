import { dither } from "./dither.js";

const POINT = 3; // the size of a dither point, in CSS pixels
const FRAME = 1000 / 12;
const INK = [232, 228, 220];
const BLOOD = [220, 31, 58];

const reduced = matchMedia("(prefers-reduced-motion: reduce)");
const button = document.querySelector("[data-motion]");
const visible = new Set();
let paused = localStorage.getItem("motion") === "paused";

function start(element, index) {
    const canvas = document.createElement("canvas");
    canvas.setAttribute("aria-hidden", "true");
    const context = canvas.getContext("2d");
    const picture = { scene: element.dataset.scene, ink: INK, options: undefined, started: null, canvas, context, image: null, pixels: null };
    if (element.dataset.drip) {
        picture.scene = "drip";
        picture.ink = BLOOD;
        picture.options = { share: Number(element.dataset.drip), seconds: Number(element.dataset.seconds), seed: index + 1 };
    }
    new ResizeObserver(([entry]) => {
        const width = Math.max(1, Math.min(480, Math.round(entry.contentRect.width / POINT)));
        const height = Math.max(1, Math.round((width * entry.contentRect.height) / entry.contentRect.width));
        canvas.width = width;
        canvas.height = height;
        picture.image = context.createImageData(width, height);
        picture.pixels = new Uint8Array(width * height);
        draw(picture);
    }).observe(element);
    new IntersectionObserver(([entry]) => {
        if (!entry.isIntersecting) {
            visible.delete(picture);
            picture.started = null;
            return;
        }
        visible.add(picture);
        // The drips start when the reader sees a part of them, and again after they were out of view.
        if (entry.intersectionRatio >= 0.2) picture.started ??= time;
        draw(picture);
    }, { threshold: [0, 0.2] }).observe(element);
    element.append(canvas);
}

let time = 2;
function draw({ scene, ink, options, started, canvas, context, image, pixels }) {
    if (!image) return;
    // While the motion is paused, a drip shows the end of the race.
    const dripTime = paused ? options?.seconds + 1 : time - (started ?? time);
    dither(scene, options ? dripTime : time, canvas.width, canvas.height, pixels, options);
    for (let i = 0; i < pixels.length; i++) image.data.set([...ink, pixels[i] * 255], i * 4);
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

const elements = document.querySelectorAll("[data-scene], [data-drip]");
if (elements.length && !reduced.matches) {
    elements.forEach(start);
    button.hidden = false;
    button.textContent = paused ? "play" : "pause";
    button.addEventListener("click", () => {
        paused = !paused;
        localStorage.setItem("motion", paused ? "paused" : "on");
        button.textContent = paused ? "play" : "pause";
        if (paused) visible.forEach(draw);
        else requestAnimationFrame(tick);
    });
    requestAnimationFrame(tick);
}
