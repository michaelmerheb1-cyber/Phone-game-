// Verify driver selection and call order. Pixel checks still require WebGL.
import assert from 'node:assert/strict';
import vm from 'node:vm';
import { readFileSync } from 'node:fs';
const html = readFileSync(new URL('../web/page.html', import.meta.url), 'utf8');
const setup = html.slice(html.indexOf('function prepareInstances'), html.indexOf('// One atomic'));
for (const renderer of [null, 'Apple GPU', 'ANGLE (Google, SwiftShader Device)']) {
	const calls = [];
	const gl = {
		getExtension: () => renderer && { UNMASKED_RENDERER_WEBGL: 1 },
		getParameter: () => renderer,
		vertexAttribDivisor(i, step) { assert.equal(this, gl); calls.push([i, step]); }
	};
	const original = gl.vertexAttribDivisor;
	const canvas = { getContext(type, options) {
		assert.equal(this, canvas);
		assert.equal(options.alpha, false);
		return type === 'webgl2' ? gl : null;
	} };
	const get = canvas.getContext;
	vm.runInNewContext(setup, { document: { getElementById: () => canvas } });
	assert.equal(canvas.getContext('webgl', { alpha: false }), null);
	assert.equal(canvas.getContext('webgl2', { alpha: false }), gl);
	assert.equal(canvas.getContext, get);
	gl.vertexAttribDivisor(12, 1);
	gl.vertexAttribDivisor(13, 0);
	gl.vertexAttribDivisor(14, 2);
	const expected = [[12, 1], [13, 0], [14, 2]];
	if (renderer?.includes('SwiftShader')) expected.unshift([12, 0]);
	else assert.equal(gl.vertexAttribDivisor, original);
	assert.deepEqual(calls, expected);
}
console.log('PASS instance stream selection');
