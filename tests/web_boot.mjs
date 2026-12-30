// Boots the exported web build without a browser, with a pretend screen, to catch start-up and script errors.
// node tests/web_boot.mjs [frames] [x,y to tap]
import fs from 'node:fs'; import vm from 'node:vm'; import path from 'node:path';
const page = path.resolve(import.meta.dirname, '../build/web/page');
const frames = +(process.argv[2] || 240);
const html = fs.readFileSync(page + '/index.html', 'utf8');
const scripts = [...html.replace('const fail = e => {', 'const fail = e => { console.log(e && e.stack && e.stack.slice(0, 700));').matchAll(/<script>([\s\S]*?)<\/script>/g)].map(m => m[1]);
const GLC = { VERTEX_SHADER: 0x8B31 };
let calls = 0, draws = 0;
const gl = new Proxy({ canvas: null, drawingBufferWidth: 780, drawingBufferHeight: 1688 }, { get(t, k) {
	if (k in t) return t[k];
	if (typeof k !== 'string') return undefined;
	if (/^[A-Z0-9_]+$/.test(k)) return 0;
	return t[k] = (...a) => { calls++;
		if (k.startsWith('draw')) draws++;
		if (k === 'getContextAttributes') return { alpha: true, depth: true, stencil: false, antialias: false };
		if (k === 'getSupportedExtensions') return ['EXT_color_buffer_float', 'OES_texture_float_linear', 'WEBGL_compressed_texture_etc'];
		if (k === 'getExtension') return /vertex_array|instanced|draw_buffers/.test(a[0]) ? null : {};
		if (k === 'getParameter') { const p = a[0]; if (p === 0x1F02) return 'WebGL 2.0'; if (p === 0x8B8C) return 'WebGL GLSL ES 3.00'; if (p === 0x1F00 || p === 0x1F01) return 'pretend'; if (p === 0x8A2B || p === 0x8A2D) return 14; if (p === 0x8A30) return 65536; if (p === 0x8A34) return 256; if (p === 0x8DFC) return 15; if ([0x8B4B, 0x9122, 0x9125].includes(p)) return 60; if (p === 0x0D3A) return new Int32Array([8192, 8192]); if ([0x8CA6, 0x8CAA, 0x8069, 0x8B8D].includes(p)) return null; return p === 0x0D33 || p === 0x84E8 ? 8192 : 32 }
		if (k === 'checkFramebufferStatus') return 0x8CD5;
		if (k === 'getError') return 0;
		if (k === 'getShaderParameter') return true;
		if (k === 'getProgramParameter') return a[1] === 0x8B82 ? true : 0;
		if (/InfoLog/.test(k)) return '';
		if (k === 'getUniformBlockIndex') return 1;
		if (k === 'getAttribLocation') return 0;
		if (k === 'fenceSync' || k.startsWith('create') || k === 'getUniformLocation') return {};
		if (k === 'clientWaitSync') return 0x911A;
		if (k === 'isContextLost') return false;
		if (k === 'getShaderPrecisionFormat') return { rangeMin: 127, rangeMax: 127, precision: 23 };
	};
} });
const el = tag => { const l = {}; return { tagName: tag.toUpperCase(), style: {}, width: 390, height: 844, dataset: {}, classList: { add() {}, remove() {} }, id: tag, hidden: false, children: [],
	addEventListener(t, f) { (l[t] ||= []).push(f) }, removeEventListener() {}, fire(t, e) { (l[t] || []).forEach(f => f({ type: t, preventDefault() {}, stopPropagation() {}, target: this, ...e })) },
	getContext: () => gl, getBoundingClientRect: () => ({ x: 0, y: 0, left: 0, top: 0, width: 390, height: 844 }), appendChild(c) { return c }, insertAdjacentElement() {}, append() {}, remove() {}, focus() {}, blur() {}, setAttribute() {}, removeAttribute() {}, set textContent(v) { this._t = v; if (this.id === 'say') console.log('PAGE SAYS:', v) }, get textContent() { return this._t || '' } } };
const canvas = Object.assign(el('canvas'), { id: 'canvas' }), els = { canvas, load: el('div'), say: Object.assign(el('div'), { id: 'say' }) };
const doc = Object.assign(el('document'), { body: el('body'), head: el('head'), documentElement: el('html'), hidden: false, visibilityState: 'visible', activeElement: canvas,
	getElementById: i => els[i] || null, getElementsByTagName: t => t === 'canvas' ? [canvas] : [], querySelector: () => el('x'), querySelectorAll: () => [], createElement: el, hasFocus: () => true, currentScript: { src: 'https://x.test/index.html' } });
let sounds = 0; const queue = []; const played = {};
const node = () => ({ connect() {}, start() { sounds++ }, stop() {}, gain: { value: 1, setTargetAtTime() {}, cancelScheduledValues() {} }, disconnect() {}, threshold: {}, ratio: {}, knee: {}, attack: {}, release: {}, playbackRate: {} });
class AudioContext { constructor() { this.state = 'running'; this.t0 = performance.now(); this.destination = {}; } get currentTime() { return (performance.now() - this.t0) / 1000 } resume() { return Promise.resolve() } suspend() {} createGain() { return node() } createBufferSource() { return node() } createDynamicsCompressor() { return node() } decodeAudioData() { return Promise.resolve({ duration: 34.03 }) } }
const w = Object.assign(el('window'), { document: doc, navigator: { userAgent: 'iPhone', platform: 'iPhone', language: 'en-US', languages: ['en-US'], maxTouchPoints: 5, getGamepads: () => [] }, location: { href: 'https://x.test/index.html', pathname: '/', search: '', hash: '' }, devicePixelRatio: 3, innerWidth: 390, innerHeight: 844, screen: { width: 390, height: 844, orientation: {} },
	isSecureContext: true, crossOriginIsolated: false, console, performance, WebAssembly, AbortController, DecompressionStream, TextDecoder, TextEncoder, URL, Blob, Response, Headers, ReadableStream, setTimeout, clearTimeout, setInterval, clearInterval, queueMicrotask, AudioContext, crypto, Uint8Array,
	matchMedia: () => ({ matches: true, addEventListener() {}, addListener() {} }), requestAnimationFrame: f => queue.push(f), cancelAnimationFrame() {}, getComputedStyle: () => ({ getPropertyValue: () => '' }), WebGL2RenderingContext: function () {}, HTMLCanvasElement: class { static [Symbol.hasInstance](x) { return x === canvas } }, indexedDB: undefined, localStorage: undefined,
	fetch: async u => { const f = path.join(page, String(u).replace(/^https:\/\/x.test\//, '')); const b = fs.readFileSync(f); return new Response(b, { headers: { 'content-type': f.endsWith('.wasm') ? 'application/wasm' : 'application/octet-stream' } }) } });
canvas.parentElement = canvas.parentNode = doc.body; gl.canvas = canvas; w.window = w; w.self = w; w.globalThis = w; w.top = w; w.parent = w;
process.on('unhandledRejection', e => { console.log('REJECTED', e?.stack?.slice(0, 900) || e) });
vm.createContext(w);
w.console.trace = console.trace; vm.runInContext("addEventListener('unhandledrejection',e=>console.log(e))", w);
vm.runInContext(scripts.join('\n;\n'), w, { filename: 'page.js' });
let n = 0; const t0 = Date.now(); let busy = 0, worst = 0, worstFrame = 0, tapTime = 0, firstFrame = 0;
const tap = (x, y) => { for (const t of ['touchstart', 'touchend']) canvas.fire(t, { touches: [], changedTouches: [{ identifier: 1, clientX: x, clientY: y, pageX: x, pageY: y }] }); w.fire('pointerdown', {}) };
const spin = setInterval(() => {
	const q = queue.splice(0); if (!q.length) { if (Date.now() - t0 > 9000) { console.log('no frames asked for'); process.exit(1) } return }
	const a = performance.now(); q.forEach(f => f(a)); const d = performance.now() - a; if (n === 60) firstFrame = d;
	if (n > 60) {
		busy += d;
		if (d > worst) { worst = d; worstFrame = n + 1 }
	}
	// Asset progress also requests frames. Only count frames after the loader closes.
	if (els.load.style.display !== "none") {
		if (Date.now() - t0 > 30000) { console.error("loader stayed open"); process.exit(1) }
		return
	}
	n++;
	if (n === 60) { const at = (process.argv[3] || '195,672').split(',').map(Number); console.log('tapping', at); const start = performance.now(); tap(...at); tapTime = performance.now() - start }
	if (n >= frames) {
		console.log(`tap handler ${tapTime.toFixed(1)} ms, first frame after tap ${firstFrame.toFixed(1)} ms, longest later frame #${worstFrame}`);
		console.log(`ran ${n} frames, ${draws} draws, ${sounds} sounds, ${(busy / (n - 61)).toFixed(2)} ms a frame, worst ${worst.toFixed(1)}`); process.exit(0) }
}, 16);
