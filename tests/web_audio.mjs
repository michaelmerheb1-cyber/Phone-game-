// Exercise the actual Web Audio adapter without requiring an audio device.
import assert from 'node:assert/strict';
import vm from 'node:vm';
import { readFileSync } from 'node:fs';
const html = readFileSync(new URL('../web/page.html', import.meta.url), 'utf8');
const start = html.indexOf('const hordeAudio');
const script = html.slice(start, html.indexOf('})();', start) + 5)
  .replace('/*SOUNDS*/{}', '{"shot":1}')
  .replace(/\/\*MUSIC\*\/[^;]+;/, readFileSync(new URL('../game/data/music.json', import.meta.url), 'utf8').trim() + ';');
const gains = [], playing = [], retries = [], events = {};
const gain = () => ({ value: 1, setTargetAtTime(v) { this.value = v }, cancelScheduledValues() {} });
class AudioContext {
  currentTime = 0;
  state = 'running';
  async resume() {}
  createDynamicsCompressor() { return { threshold: {}, ratio: {}, knee: {}, attack: {}, release: {}, connect() {} } }
  createGain() {
    const bus = { gain: gain(), connect(to) { this.to = to }, disconnect() {} };
    gains.push(bus);
    return bus;
  }
  createBufferSource() {
    return { playbackRate: {}, connect(to) { this.to = to }, start(at) { this.at = at; playing.push(this) }, stop() { this.stopped = true } };
  }
  async decodeAudioData(data) { return { duration: 34, name: data.toString() } }
}
let failures = 0;
const page = { window: { AudioContext }, navigator: {}, document: { addEventListener() {} },
  addEventListener: (name, fn) => events[name] = fn,
  setTimeout: (fn, ms) => { if (ms < 4000) retries.push(fn) },
  fetch: async name => ({ ok: !name.endsWith('m_rush_drive.mp3') || failures++ > 0,
    status: 503, arrayBuffer: async () => name }) };
vm.runInNewContext(script, page);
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
