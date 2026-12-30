// Exercise the actual Web Audio adapter without requiring an audio device.
import assert from 'node:assert/strict';
import vm from 'node:vm';
import { readFileSync } from 'node:fs';
const exported = process.argv.includes('--exported');
const html = readFileSync(new URL(exported ? '../build/web/page/index.html' : '../web/page.html', import.meta.url), 'utf8');
const start = html.indexOf('const hordeAudio');
const script = html.slice(start, html.indexOf('})();', start) + 5)
  .replace('/*SOUNDS*/{}', readFileSync(new URL('../game/data/sounds.json', import.meta.url), 'utf8').trim())
  .replace(/\/\*MUSIC\*\/[^;]+;/, readFileSync(new URL('../game/data/music.json', import.meta.url), 'utf8').trim() + ';');
const gains = [], playing = [], retries = [], events = {};
const gain = () => ({ value: 1, setTargetAtTime(v, at, seconds) { this.seconds = seconds; this.target = v; this.value = v }, cancelScheduledValues() {} });
class AudioContext {
  currentTime = 0;
  state = 'running';
  async resume() { page.ctx = this; this.state = 'running' }
  async suspend() { this.state = 'suspended' }
  createDynamicsCompressor() { return { threshold: {}, ratio: {}, knee: {}, attack: {}, release: {}, connect() {} } }
  createGain() {
    const bus = { gain: gain(), connect(to) { this.to = to }, disconnect() {} };
    gains.push(bus);
    return bus;
  }
  createBufferSource() {
    return { playbackRate: {}, connect(to) { this.to = to }, start(at, offset) { this.offset = offset; this.at = at; playing.push(this) }, stop(at) { this.stopped = true; this.stopAt = at } };
  }
  async decodeAudioData(data) { return { duration: 34, name: data.toString() } }
}
let failures = 0;
const deadlines = new Set();
const page = { AbortController, clearTimeout: fn => deadlines.delete(fn), window: { AudioContext }, navigator: {}, document: { addEventListener(name, fn) { events[name] = fn } },
  addEventListener: (name, fn) => events[name] = fn,
  setTimeout: (fn, ms) => { if (ms < 4000) retries.push(fn); else if (ms === 8000) deadlines.add(fn); return fn },
  fetch: async name => ({ ok: !name.endsWith('m_rush_drive.mp3') || failures++ > 0,
    status: 503, arrayBuffer: async () => name }) };
// Inspect references in the actual mixer without exposing a diagnostic API in the game.
vm.runInNewContext(script.replace('return api;', 'window.cached = () => Object.keys(buf).filter(k => k.startsWith("m_")); return api;'), page);
const audio = page.window.hordeAudio;
const flush = () => new Promise(resolve => setImmediate(resolve));
audio.mix(0.8, 0.6);
await events.pointerdown();
await flush();
const [master, music, fx, song, out] = gains;
assert.equal(out.gain.value, .8);
assert.equal(music.gain.value, .8);
assert.equal(fx.gain.value, .6);
audio.play('shot', -3, 1, false);
assert.equal(playing[0].to.to, fx);
audio.cue('shop');
await flush();
assert.equal(playing[1].to.to.to, music);
assert.equal(playing[1].to.gain.value, 10 ** (-11 / 20));
audio.cue('rush');
await flush();
assert.equal(retries.length, 1);
assert.ok(!playing[1].stopped);
await retries.pop()();
await flush();
assert.ok(playing[1].stopped);
assert.equal(playing[2].buffer.name, 'sounds/m_rush_drive.mp3');
audio.mix(1, 0);
const count = playing.length;
audio.play('shot', -3, 1, false);
assert.equal(playing.length, count);
audio.mute(true);
assert.equal(master.gain.value, 0);
audio.mute(false);
assert.equal(master.gain.value, 1);
assert.equal(fx.gain.value, 0);
console.log('PASS audio buses, mute, cue retry and previous track continuity');

// The rhythm can start even when a supporting layer needs another fetch.
const fetchAsset = page.fetch;
let misses = 0;
page.fetch = async name => name.endsWith('m_boss_fast.mp3') && misses++ === 0
  ? { ok: false, status: 503 } : fetchAsset(name);
audio.fresh();
audio.cue('boss');
await flush();
const drums = playing.find(p => p.buffer.name.endsWith('m_boss_drums.mp3'));
assert.ok(drums && !drums.stopped);
assert.equal(retries.length, 1);
audio.layer(3, -9);
page.ctx.currentTime = 1.3;
await retries.pop()();
await flush();
const lead = playing.find(p => p.buffer.name.endsWith('m_boss_fast.mp3'));
assert.ok(lead && !drums.stopped);
assert.ok(lead.at > page.ctx.currentTime);
assert.ok(Math.abs(lead.at - drums.at - (lead.offset - drums.offset)) < 1e-6);
assert.equal(playing.filter(p => p.buffer === drums.buffer).length, 1);
assert.equal(lead.to.gain.target, 10 ** (-9 / 20));
page.fetch = async name => name.endsWith('m_hall_tune.mp3') ? { ok: false, status: 503 } : fetchAsset(name);
audio.cue('hall');
await flush();
assert.equal(retries.length, 1);
audio.cue('menu');
await flush();
const menuCount = playing.length;
await retries.pop()();
await flush();
assert.equal(playing.length, menuCount);
assert.equal(retries.length, 0);
console.log('PASS late music layer joins on beat without restarting drums or leaking into menus');

// A crowded volley must not erase attack timing or the bell response.
audio.mix(1, 1);
playing[0].onended();
audio.play('ratchet', -14, 1, false);
assert.equal(playing.at(-1).buffer.name, 'sounds/ratchet.wav');
assert.equal(playing.at(-1).playbackRate.value, 1);
assert.equal(playing.at(-1).to.to, fx);
playing.at(-1).onended();
const volley = playing.length;
for (let i = 0; i < 13; ++i) audio.play('shot', -12, 1, false);
assert.equal(playing.length - volley, 12);
for (const key of ['rush', 'rune', 'surge', 'click', 'windup', 'bell_perfect', 'slam', 'dead']) {
  audio.play(key, -6, 1, true);
  assert.equal(playing.at(-1).buffer.name, 'sounds/' + key + '.wav');
}
const burst = playing.slice(volley);
assert.equal(burst.length, 20);
assert.equal(burst.filter(s => !s.stopped).length, 16);
for (const s of burst.slice(0, 4)) {
  assert.ok(s.stopped);
  assert.equal(s.to.gain.target, 0);
  s.onended();
}
audio.play('shot', -6, 1, false);
assert.equal(playing.length - volley, 20);
for (const s of burst.slice(4)) s.onended();
audio.play('shot', -6, 1, false);
assert.equal(playing.length - volley, 21);
playing.at(-1).onended();
for (let i = 0; i < 16; ++i) audio.play('click', -10, 1, true);
for (const key of ['snort', 'wax', 'bell_weak']) {
  audio.play(key, -6, 1, true);
  assert.equal(playing.at(-1).buffer.name, 'sounds/' + key + '.wav');
}
console.log('PASS warnings and bell replace old shots at the voice limit');

// Reviving keeps the music clock and the UI click, but frees combat voices
// immediately even while the previous buffers fade.
const beforeReset = playing.length;
const oldCue = audio.at();
audio.clearCombat();
assert.equal(audio.at(), oldCue);
for (const s of playing.slice(-3)) {
  assert.ok(s.stopped);
  assert.equal(s.to.gain.target, 0);
}
assert.ok(!playing.at(-4).stopped);
audio.play('bell', -6, 1, true);
assert.equal(playing.length, beforeReset + 1);
assert.equal(playing.at(-1).buffer.name, 'sounds/bell.wav');
console.log('PASS revive fades old combat voices and preserves the clock');

// A denied write must remove the old recovery copy or it could replay a payout.
const recoveryStart = html.indexOf('window.hordeRecovery =');
const source = html.slice(recoveryStart, html.indexOf('})();', recoveryStart) + 5);
const storage = new Map();
const lifecycle = {};
const listen = (event, fn) => lifecycle[event] = fn;
const recovery = { window: {}, document: { addEventListener: listen },
  addEventListener: listen, localStorage: {
  getItem: key => storage.get(key) ?? null,
  setItem: (key, value) => storage.set(key, value),
  removeItem: key => storage.delete(key)
} };
vm.runInNewContext(source, recovery);
const journal = recovery.window.hordeRecovery;
assert.equal(journal.read(), null);
lifecycle.pagehide(); // The engine has not attached yet.
let pauses = 0;
journal.onHide(() => { pauses++; journal.write('paused') });
recovery.document.hidden = false;
lifecycle.visibilitychange();
assert.equal(pauses, 0);
recovery.document.hidden = true;
lifecycle.visibilitychange();
assert.equal(journal.read(), 'paused');
lifecycle.pagehide();
assert.equal(pauses, 2);
assert.equal(journal.write('active'), true);
assert.equal(journal.read(), 'active');
recovery.localStorage.setItem = () => { throw Error('quota') };
assert.equal(journal.write('paid'), false);
assert.equal(journal.read(), null);
delete recovery.localStorage;
assert.equal(journal.read(), null);
assert.equal(journal.write('ignored'), false);

// Hidden tabs cannot queue a burst of stale warnings. A suspended graph
// resumes in place, while a closed one needs replacement on the next tap.
page.document.hidden = true;
events.visibilitychange();
const hidden = playing.length;
audio.play('windup', 0, 1, true);
await events.pointerdown();
assert.equal(playing.length, hidden);
assert.equal(audio.at(), -1);
const priorContext = page.ctx;
// A cached page may report visible before pageshow, or the reverse.
events.pagehide();
page.document.hidden = false;
events.visibilitychange();
await events.pointerup();
assert.equal(audio.at(), -1);
events.pageshow();
assert.equal(audio.at(), oldCue);
events.pagehide();
assert.equal(audio.at(), -1);
page.document.hidden = true;
events.pageshow();
assert.equal(audio.at(), -1);
page.document.hidden = false;
events.visibilitychange();
assert.equal(page.ctx, priorContext);
assert.equal(audio.at(), oldCue);
audio.mix(.45, .65);
audio.layer(0, -8);
page.ctx.currentTime = 34.31;
page.ctx.state = 'closed';
assert.equal(audio.at(), -1);
events.visibilitychange();
assert.equal(page.ctx.state, 'closed');
await events.pointerdown();
await flush();
assert.notEqual(page.ctx, priorContext);
const restarted = playing.slice(hidden);
assert.ok(restarted.length > 0 && restarted.every(x => x.loop));
assert.equal(restarted[0].buffer.name, playing.slice(0, hidden).filter(x => x.loop && !x.stopped)[0].buffer.name);
assert.equal(restarted[0].to.gain.value, 10 ** (-8 / 20));
assert.equal(restarted[0].to.to.to.gain.value, .45);
const previousMenu = playing.slice(0, hidden).filter(x => x.loop && !x.stopped)[0];
const expectedOffset = 1 + (34.62 - previousMenu.at + previousMenu.offset - 1) % 32;
assert.ok(Math.abs(restarted[0].offset - expectedOffset) < .001);
page.ctx.currentTime = 1.12;
assert.ok(Math.abs(audio.at() - 35.5) < .001);
audio.play('bell', -5, 1, true);
assert.equal(playing.at(-1).to.to.gain.value, .65);
const afterReset = playing.length;
await events.pointerup();
await flush();
assert.equal(playing.length, afterReset);
console.log('PASS hidden, suspended and closed audio sessions, beat position and retained mix');

// Restart during the transition to the shop. The outgoing track and
// the scheduled one must both finish before the new opening downbeat.
page.fetch = fetchAsset;
audio.cue('shop');
await flush();
const scheduledShop = playing.at(-1);
assert.ok(scheduledShop.at > page.ctx.currentTime);
audio.forget();
assert.equal(audio.at(), -1);
for (const track of [restarted[0], scheduledShop]) {
  assert.equal(track.stopAt, page.ctx.currentTime + .1);
  assert.equal(track.to.to.gain.target, 0);
}
audio.cue('hall');
await flush();
const pulse = playing.findLast(s => s.buffer.name.endsWith('m_hall_pulse.mp3'));
assert.equal(pulse.offset, 1);
assert.equal(pulse.at, page.ctx.currentTime + .12);
assert.equal(pulse.to.gain.value, 10 ** (-6 / 20));
assert.equal(pulse.to.to.to.gain.value, .45);
page.ctx.currentTime = pulse.at + .5;
assert.ok(Math.abs(audio.at() - .5) < .001);
console.log('PASS new run fades scheduled tracks and starts a fresh bar');

// Already playing explosions leave space when the boss starts winding up.
audio.clearCombat();
audio.play('boom', -2, 1, false, -10);
const blast = playing.at(-1);
audio.play('boom', -18, 1, false, -10);
const distant = playing.at(-1);
audio.play('ratchet', -14, 1, false, -22);
const followup = playing.at(-1);
audio.play('spread', -21, .78, false, -25);
const recovering = playing.at(-1);
audio.play('windup', -5, 1, true);
const warning = playing.at(-1);
audio.duck();
audio.duck();
assert.equal(followup.to.gain.value, 10 ** (-22 / 20));
assert.equal(recovering.to.gain.value, 10 ** (-25 / 20));
assert.equal(blast.to.gain.value, 10 ** (-10 / 20));
assert.equal(distant.to.gain.value, 10 ** (-18 / 20));
assert.equal(warning.to.gain.value, 10 ** (-5 / 20));
assert.equal(audio.at(), .5);
console.log('PASS boss warning caps active explosions without changing the beat');

// The first rush returns to the hall. The final rush leads to the boss.
const cached = page.window.cached;
audio.soon('rush');
await flush();
assert.equal(cached().length, 12);
audio.cue('rush');
await flush();
audio.cue('hall');
await flush();
assert.equal(playing.findLast(s => s.buffer.name.endsWith('m_hall_pulse.mp3')).buffer, pulse.buffer);
audio.cue('rush');
await flush();
audio.soon('boss');
await flush();
assert.equal(cached().length, 11);
assert.ok(cached().every(k => k.startsWith('m_boss') || k.startsWith('m_rush')));
audio.cue('boss');
await flush();
assert.equal(cached().length, 7);
audio.cue('shop');
await flush();
assert.equal(cached().join(), 'm_shop_room');
// Abandoned decodes may complete after the next game has started.
audio.soon('hall');
audio.forget();
await flush();
assert.equal(cached().length, 0);
audio.cue('hall_choir');
await flush();
assert.equal(cached().length, 8);
assert.ok(cached().includes('m_tune_choir'));
console.log('PASS hall reprise reuses buffers and completed fights release decoded layers');

// A pending download is different from an HTTP error. It must not
// hold the rhythm hostage, even when this layer is not audible yet.
let release;
const decodeNow = page.ctx.decodeAudioData.bind(page.ctx);
page.ctx.decodeAudioData = data => data.toString().endsWith('m_boss_fast2.mp3')
  ? new Promise(resolve => { release = () => resolve(decodeNow(data)) })
  : decodeNow(data);
audio.fresh();
audio.cue('boss');
await flush();
const early = playing.findLast(s => s.buffer.name.endsWith('m_boss_drums.mp3'));
assert.ok(early && !early.stopped);
assert.equal(cached().length, 6);
assert.equal(retries.length, 0);
audio.layer(6, -10);
page.ctx.currentTime = early.at + 3.1;
page.ctx.decodeAudioData = decodeNow;
release();
await flush();
const late = playing.at(-1);
assert.ok(late.buffer.name.endsWith('m_boss_fast2.mp3'));
assert.equal(late.at, early.at + 3.5);
assert.equal(late.offset, early.offset + 3.5);
assert.equal(late.to.gain.target, 10 ** (-10 / 20));
assert.equal(cached().length, 7);
audio.cue('shop');
await flush();
audio.cue('boss');
await flush();
assert.equal(cached().length, 7); // compressed files are still local
let abandon;
page.fetch = name => name.endsWith('m_tune_vault.mp3')
  ? new Promise(resolve => { abandon = () => resolve(fetchAsset(name)) })
  : fetchAsset(name);
audio.cue('hall_vault');
await flush();
audio.cue('shop');
await flush();
const shopCount = playing.length;
abandon();
await flush();
assert.equal(playing.length, shopCount);
assert.equal(cached().join(), 'm_shop_room');
console.log('PASS stalled music downloads join on beat or expire when the scene changes');

// A successful response can still stall during body transfer.
page.fetch = async (name, { signal }) => name.endsWith('m_tune_treasury.mp3')
  ? { ok: true, arrayBuffer: () => new Promise((_, reject) =>
      signal.addEventListener('abort', () => reject(signal.reason))) }
  : fetchAsset(name);
audio.cue('hall_treasury');
await flush();
assert.equal(deadlines.size, 1);
for (const expire of deadlines) expire();
await flush();
assert.equal(deadlines.size, 0);
assert.equal(retries.length, 1);
page.fetch = fetchAsset;
retries.pop()();
await flush();
assert.ok(cached().includes('m_tune_treasury'));
assert.equal(deadlines.size, 0);
console.log('PASS a stalled audio response releases its slot and retries');

// The bell clock starts with the run even if the first pulse is late.
// The first audible bar must not reset the counter or replay spent beats.
audio.forget();
const runStart = page.ctx.currentTime;
let pulseReady;
page.ctx.decodeAudioData = data => data.toString().endsWith('m_hall_pulse.mp3')
  ? new Promise(resolve => { pulseReady = () => resolve(decodeNow(data)) })
  : decodeNow(data);
audio.cue('hall');
await flush();
assert.equal(audio.at(), 0);
page.ctx.currentTime = runStart + 1.8;
assert.ok(Math.abs(audio.at() - 1.68) < 1e-6);
page.ctx.decodeAudioData = decodeNow;
pulseReady();
await flush();
const firstPulse = playing.findLast(s => s.buffer.name.endsWith('m_hall_pulse.mp3'));
assert.ok(Math.abs(firstPulse.at - runStart - 2.12) < 1e-6);
assert.equal(firstPulse.offset, 3);
page.ctx.currentTime = firstPulse.at;
assert.ok(Math.abs(audio.at() - 2) < 1e-6);
assert.ok(playing.slice(-8).every(s => s.at === firstPulse.at && s.offset === firstPulse.offset));
console.log('PASS a slow first downbeat joins the running bell clock without rewinding');

// A loop can pass while the device has no network. ArrayBuffer
// completion still needs to choose an offset inside the loop.
audio.forget();
let readyRoom;
page.ctx.decodeAudioData = data => new Promise(resolve => { readyRoom = () => resolve(decodeNow(data)) });
const secondStart = page.ctx.currentTime;
audio.cue('shop');
await flush();
page.ctx.currentTime = secondStart + 33.32;
page.ctx.decodeAudioData = decodeNow;
readyRoom();
await flush();
const room = playing.at(-1);
assert.ok(room.buffer.name.endsWith('m_shop_room.mp3'));
assert.ok(Math.abs(room.at - secondStart - 33.62) < 1e-6);
assert.equal(room.offset, 2.5);
page.ctx.currentTime = room.at;
assert.ok(Math.abs(audio.at() - 33.5) < 1e-6);
console.log('PASS delayed first track wraps its sample offset without wrapping the bell');

// Keep a fast paired handoff without speeding up the gradual crowd mix.
audio.fresh();
audio.cue('hall');
await flush();
const hallLayers = playing.slice(-8);
audio.layer(1, -60);
audio.layer(5, -14);
audio.layer(2, -8);
assert.equal(hallLayers[1].to.gain.seconds, .105);
assert.equal(hallLayers[5].to.gain.seconds, .105);
assert.equal(hallLayers[2].to.gain.seconds, .3);
console.log('PASS paired bass handoff uses matched fades and leaves crowd percussion gradual');

// A mid-rush restore has no home cue yet. Warm the correct hall while
// the rush plays, then enter on the next bar with no additional decodes.
audio.forget();
audio.cue('rush');
await flush();
assert.equal(cached().length, 4);
let decoded = 0;
page.ctx.decodeAudioData = data => { decoded++; return decodeNow(data) };
audio.soon('hall_belfry');
await flush();
assert.equal(decoded, 8);
assert.equal(cached().length, 12);
const rushStart = playing.at(-1).at;
page.ctx.currentTime = rushStart + 1.2;
audio.cue('hall_belfry');
await flush();
const reprise = playing.slice(-8);
assert.equal(decoded, 8);
assert.ok(reprise.every(source => Math.abs(source.at - rushStart - 2) < .00001));
assert.ok(reprise.some(source => source.buffer.name.endsWith('m_tune_belfry.mp3')));
assert.ok(reprise[6].buffer.name.endsWith('m_tune_return_belfry.mp3'));
assert.equal(cached().length, 12);
audio.soon('rush');
audio.cue('rush');
await flush();
assert.equal(decoded, 8);
audio.soon('boss');
await flush();
assert.equal(cached().length, 11);
assert.ok(!cached().includes('m_tune_belfry'));
console.log('PASS restored rush prepares the returning hall and releases it for the boss');

// Restore in the middle of a beat after a complete loop. Preserve the
// phrase, then land the next boss on the original beat grid.
audio.forget();
const tapAt = page.ctx.currentTime;
audio.seekRun(46.15);
audio.cue('hall');
await flush();
const resumedHall = playing.slice(-8);
assert.equal(audio.at(), 46.15);
assert.ok(resumedHall.every(s => Math.abs(s.offset - 15.15) < .00001 && s.at === tapAt + .12));
page.ctx.currentTime = tapAt + .22;
audio.seekRun(0);
assert.ok(Math.abs(audio.at() - 46.25) < .00001);
audio.cue('boss');
await flush();
assert.ok(playing.slice(-7).every(s => Math.abs(s.at - tapAt - .47) < .00001 && s.offset === 1.5));
audio.forget();
audio.cue('hall');
await flush();
assert.equal(audio.at(), 0);
assert.equal(playing.at(-1).offset, 1);
console.log('PASS a fractional score bookmark restores every layer and preserves the next boss beat');

// The saved phrase can start one or more bars before the decoder is ready.
// Changing cues must not discard whole bars or restart the arrangement.
for (const next of ['rush', 'boss', 'hall_belfry']) {
  for (const position of [1.2, 1.89, 1.97, 3.97]) {
    for (const wait of [0, .1, 2.8, 7.1, 34.5]) {
      audio.forget();
      audio.cue(next === 'hall_belfry' ? 'rush' : 'hall', 0);
      await flush();
      const zero = playing.at(-1).at;
      page.ctx.currentTime = zero + position;
      const from = (next === 'hall_belfry' ? Math.ceil : Math.floor)(position / 2) * 2;
      const mark = playing.length;
      audio.cue(next, from);
      page.ctx.currentTime += wait;
      await flush();
      const layers = playing.slice(mark);
      assert.equal(layers.length, { rush: 4, boss: 7, hall_belfry: 8 }[next]);
      for (const source of layers) {
        const elapsed = source.at - zero - from;
        if (next === 'hall_belfry' && position + wait + .04 > from) {
          assert.ok(source.at - page.ctx.currentTime <= .540001);
        }
        assert.ok(Math.abs(elapsed * 2 - Math.round(elapsed * 2)) < 1e-6);
        assert.ok(Math.abs(source.offset - 1 - Math.round(elapsed * 2) / 2 % 32) < 1e-6);
      }
    }
  }
}
console.log('PASS 60 cue transitions retain the saved bar across beat boundaries and slow decodes');
