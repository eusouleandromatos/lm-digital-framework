/* Orbe · porta em JavaScript puro do componente "Orb" do React Bits (variante JS-CSS, WebGL2, sem dependências).
   Fonte: https://reactbits.dev (MIT). Mesmos shaders e mesma dinâmica: intensidade ao passar o mouse, rotação,
   acompanhamento do cursor, pulso ao clicar e entrada animada.
   Uso: montarOrbe(container, { colors:['#9c43fe','#4cc2e9','#101499'], hoverIntensity:1, trail:1, rotateOnHover:true, followCursor:true }) */
(function () {
const INTRO_SECONDS = 1.1, FOCAL = 3.2;
const VERTEX = `#version 300 es
in vec2 aPosition;
void main() {
  gl_Position = vec4(aPosition, 0.0, 1.0);
}`;
const FRAGMENT = `#version 300 es
precision highp float;
uniform vec2 uResolution;
uniform float uTime;
uniform float uRotation;
uniform vec2 uReach;
uniform float uNear;
uniform float uAwake;
uniform vec3 uBackground;
uniform vec3 uColor1;
uniform vec3 uColor2;
uniform vec3 uColor3;
uniform float uScale;
uniform float uWobble;
uniform float uGlow;
uniform float uBleed;
uniform float uHighlight;
uniform float uSwirl;
uniform float uOrbit;
uniform vec2 uEcho;
uniform float uReveal;
uniform float uOpacity;
uniform float uTrail;
uniform vec2 uTilt;
out vec4 outColor;

vec3 hash33(vec3 p3) {
  p3 = fract(p3 * vec3(0.1031, 0.11369, 0.13787));
  p3 += dot(p3, p3.yxz + 19.19);
  return -1.0 + 2.0 * fract(vec3(p3.x + p3.y, p3.x + p3.z, p3.y + p3.z) * p3.zyx);
}

float snoise3(vec3 p) {
  const float K1 = 0.333333333;
  const float K2 = 0.166666667;
  vec3 i = floor(p + (p.x + p.y + p.z) * K1);
  vec3 d0 = p - (i - (i.x + i.y + i.z) * K2);
  vec3 e = step(vec3(0.0), d0 - d0.yzx);
  vec3 i1 = e * (1.0 - e.zxy);
  vec3 i2 = 1.0 - e.zxy * (1.0 - e);
  vec3 d1 = d0 - (i1 - K2);
  vec3 d2 = d0 - (i2 - K1);
  vec3 d3 = d0 - 0.5;
  vec4 h = max(0.6 - vec4(dot(d0, d0), dot(d1, d1), dot(d2, d2), dot(d3, d3)), 0.0);
  vec4 n = h * h * h * h * vec4(dot(d0, hash33(i)), dot(d1, hash33(i + i1)), dot(d2, hash33(i + i2)), dot(d3, hash33(i + 1.0)));
  return dot(vec4(31.316), n);
}

float light1(float intensity, float attenuation, float dist) {
  return intensity / (1.0 + dist * attenuation);
}

float light2(float intensity, float attenuation, float dist) {
  return intensity / (1.0 + dist * dist * attenuation);
}

vec4 draw(vec2 uv) {
  float rawLen = length(uv);
  vec2 dir = rawLen > 0.0001 ? uv / rawLen : vec2(1.0, 0.0);
  float reachAmount = length(uReach);
  vec2 reachDir = reachAmount > 0.00001 ? uReach / reachAmount : vec2(1.0, 0.0);
  float facing = exp((dot(dir, reachDir) - 1.0) * 3.2);
  float len = max(rawLen - reachAmount * facing * smoothstep(0.25, 0.65, rawLen), 0.0);
  uv = dir * len;
  float ang = atan(dir.y, dir.x);
  float invLen = len > 0.0 ? 1.0 / len : 0.0;
  float near = facing * uNear;
  float bgLuminance = dot(uBackground, vec3(0.299, 0.587, 0.114));

  float n0 = snoise3(vec3(uv * 0.65, uTime * 0.5)) * 0.5 + 0.5;
  float r0 = mix(0.8 - 0.04 * uWobble, 0.8 + 0.04 * uWobble, n0);
  float d0 = distance(uv, (r0 * invLen) * uv);
  float v0 = light1(1.0, 10.0 / uGlow, d0);
  v0 *= smoothstep(r0 * 1.05, r0, len);
  float reach = max(uBleed, 0.04);
  float innerFade = smoothstep(r0 * (1.0 - 0.2 * reach), r0 * (1.0 - 0.05 * reach), len);
  v0 *= mix(innerFade, 1.0, bgLuminance * 0.7 * min(uBleed, 1.0));
  float body = smoothstep(0.8 - 0.2 * reach, 0.8, len);
  float cl = cos(ang + uSwirl) * 0.5 + 0.5;

  vec2 pos = vec2(cos(uOrbit), sin(uOrbit)) * r0;
  float d = distance(uv, pos);
  vec2 head = vec2(cos(uOrbit), sin(uOrbit));
  float lag = atan(head.x * dir.y - head.y * dir.x, dot(dir, head));
  float trail = uTrail > 0.0 ? smoothstep(0.0, 0.35, lag) * exp(-max(lag, 0.0) * 2.6 / uTrail) : 0.0;
  float v1 = (light2(1.5, 5.0, d) + trail * 0.6) * uHighlight;
  v1 *= light1(1.0, 50.0, d0);
  float band = v0 * smoothstep(1.0, mix(0.6, 1.0, n0 * 0.5), len) * body;
  float heat = pow(clamp(band / 0.82, 0.0, 1.0), 3.0);
  float bloom = light2(1.0, 160.0 / uGlow, max(len - r0, 0.0)) * smoothstep(0.4, 0.0, len - r0) * step(r0, len);

  float v2 = smoothstep(1.0, mix(0.6, 1.0, n0 * 0.5), len);
  float v3 = body;

  vec3 colBase = mix(uColor1, uColor2, cl);
  float fadeAmount = mix(1.0, 0.1, bgLuminance);

  float echoD = abs(len - r0 - uEcho.x);
  float echo = light1(1.0, 60.0, echoD) * smoothstep(0.12, 0.0, echoD) * uEcho.y;

  vec3 darkCol = mix(uColor3, colBase, v0);
  darkCol = (darkCol + v1) * v2 * v3 * (1.0 + uAwake + near * 0.35) + mix(colBase, vec3(1.0), 0.25) * heat * (0.28 + near * 0.3);
  darkCol = clamp(darkCol + colBase * (bloom * 0.1 + echo), 0.0, 1.0);

  vec3 lightCol = (colBase + v1) * mix(1.0, v2 * v3, fadeAmount);
  lightCol = mix(uBackground, lightCol, clamp(v0 + echo, 0.0, 1.0));
  lightCol = mix(lightCol, colBase, clamp(v0, 0.0, 1.0) * clamp(near * 0.4 + uAwake, 0.0, 0.6));
  lightCol = clamp(mix(lightCol, vec3(1.0), clamp(v1 * 0.35, 0.0, 0.6)), 0.0, 1.0);

  vec3 finalCol = mix(darkCol, lightCol, bgLuminance);
  float alpha = max(max(finalCol.r, finalCol.g), finalCol.b);
  return vec4(finalCol / (alpha + 1e-5), alpha);
}

vec2 toPlane(vec2 p, out float hit) {
  float cx = cos(uTilt.x);
  float sx = sin(uTilt.x);
  float cy = cos(uTilt.y);
  float sy = sin(uTilt.y);
  vec3 ex = vec3(cy, 0.0, -sy);
  vec3 ey = vec3(sy * sx, cx, cy * sx);
  vec3 normal = vec3(sy * cx, -sx, cy * cx);
  vec3 origin = vec3(0.0, 0.0, 3.2);
  vec3 ray = vec3(p, -3.2);
  float denom = dot(normal, ray);
  float t = -dot(normal, origin) / (abs(denom) > 0.00001 ? denom : -0.00001);
  hit = t > 0.0 ? 1.0 : 0.0;
  vec3 q = origin + ray * t;
  return vec2(dot(q, ex), dot(q, ey));
}

void main() {
  vec2 uv = (gl_FragCoord.xy - uResolution * 0.5) / min(uResolution.x, uResolution.y) * 2.0;
  uv *= uScale;
  float hit = 1.0;
  if (abs(uTilt.x) + abs(uTilt.y) > 0.0001) uv = toPlane(uv, hit);

  float s = sin(uRotation);
  float c = cos(uRotation);
  uv = vec2(c * uv.x - s * uv.y, s * uv.x + c * uv.y);

  vec4 col = draw(uv);
  float dither = (fract(sin(dot(gl_FragCoord.xy, vec2(12.9898, 78.233))) * 43758.5453) - 0.5) / 255.0;
  float alpha = clamp(col.a * hit * uReveal * uOpacity + dither, 0.0, 1.0);
  outColor = vec4(col.rgb * alpha * alpha, alpha);
}`;
const clamp = (v, a, b) => Math.min(b, Math.max(a, v));
function compile(gl, type, source) { const s = gl.createShader(type); gl.shaderSource(s, source); gl.compileShader(s); if (gl.getShaderParameter(s, gl.COMPILE_STATUS)) return s; console.warn(gl.getShaderInfoLog(s)); gl.deleteShader(s); return null; }
function link(gl) { const v = compile(gl, gl.VERTEX_SHADER, VERTEX), f = compile(gl, gl.FRAGMENT_SHADER, FRAGMENT), p = gl.createProgram(); if (!v || !f) return null; gl.attachShader(p, v); gl.attachShader(p, f); gl.bindAttribLocation(p, 0, "aPosition"); gl.linkProgram(p); if (!gl.getProgramParameter(p, gl.LINK_STATUS)) return null; const u = {}; const n = gl.getProgramParameter(p, gl.ACTIVE_UNIFORMS); for (let i = 0; i < n; i++) { const info = gl.getActiveUniform(p, i); u[info.name] = gl.getUniformLocation(p, info.name); } return { program: p, uniforms: u }; }

window.montarOrbe = function (container, opts = {}) {
  const pal = opts.colors || ["#9c43fe", "#4cc2e9", "#101499"];
  const s = { colors: [pal[0] ?? "#9c43fe", pal[1] ?? pal[0] ?? "#4cc2e9", pal[2] ?? "#101499"], hue: opts.hue || 0, backgroundColor: opts.backgroundColor || "#000000",
    size: clamp(opts.size ?? 1, .1, 3), glow: clamp(opts.glow ?? 1, .1, 5), bleed: clamp(opts.bleed ?? 1, 0, 4), wobble: Math.max(0, opts.wobble ?? 1), highlight: Math.max(0, opts.highlight ?? 1),
    trail: Math.max(0, opts.trail ?? 1), tiltX: clamp(opts.tiltX || 0, -70, 70), tiltY: clamp(opts.tiltY || 0, -70, 70), speed: opts.speed ?? 1, hoverIntensity: Math.max(0, opts.hoverIntensity ?? 1),
    rotateOnHover: opts.rotateOnHover ?? true, forceHoverState: !!opts.forceHoverState, followCursor: opts.followCursor ?? true, clickPulse: opts.clickPulse ?? true, intro: opts.intro ?? true, opacity: clamp(opts.opacity ?? 1, 0, 1), paused: false, dpr: opts.dpr };
  container.classList.add("orb-container");
  const canvas = document.createElement("canvas"); canvas.className = "orb-canvas"; container.appendChild(canvas);
  const gl = canvas.getContext("webgl2", { alpha: true, premultipliedAlpha: true, antialias: false, depth: false, stencil: false });
  if (!gl) { container.classList.add("orbe-css"); return; }
  const program = link(gl); if (!program) { container.classList.add("orbe-css"); return; }
  const u = program.uniforms;
  const buffer = gl.createBuffer(); const vao = gl.createVertexArray(); gl.bindVertexArray(vao); gl.bindBuffer(gl.ARRAY_BUFFER, buffer);
  gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW); gl.enableVertexAttribArray(0); gl.vertexAttribPointer(0, 2, gl.FLOAT, false, 0, 0);
  const probe = document.createElement("canvas").getContext("2d", { willReadFrequently: true });
  const reduce = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  const cache = new Map();
  const parse = value => { if (cache.has(value)) return cache.get(value); probe.clearRect(0, 0, 1, 1); probe.fillStyle = "#000"; probe.fillStyle = value; probe.fillRect(0, 0, 1, 1); const [r, g, b, a] = probe.getImageData(0, 0, 1, 1).data; const rgb = a ? [r / 255, g / 255, b / 255] : [0, 0, 0]; cache.set(value, rgb); return rgb; };
  const shiftHue = (rgb, deg) => { if (!deg) return rgb; const a = deg * Math.PI / 180, c = Math.cos(a), sn = Math.sin(a), [r, g, b] = rgb; const y = .299 * r + .587 * g + .114 * b, i = .596 * r - .274 * g - .322 * b, q = .211 * r - .523 * g + .312 * b; const ni = i * c - q * sn, nq = i * sn + q * c; return [y + .956 * ni + .621 * nq, y - .272 * ni - .647 * nq, y - 1.106 * ni + 1.703 * nq]; };
  const view = { width: 1, height: 1 }, pointer = { x: 0, y: 0, inside: false };
  const state = { time: 0, swirl: 0, orbit: 0, echo: 1, rotation: 0, hover: 0, near: 0, reachX: 0, reachY: 0, reachSpeedX: 0, reachSpeedY: 0, pulse: 0, pulseSpeed: 0, kick: s.intro && !reduce ? 2.5 : 0, reveal: s.intro && !reduce ? 0 : 1 };
  let raf = 0, last = 0, visible = true;
  const toOrb = (x, y) => { const side = Math.min(view.width, view.height), scale = 1 / (s.size * (1 + state.pulse)); let ux = ((x - view.width / 2) / side) * 2 * scale, uy = ((view.height / 2 - y) / side) * 2 * scale;
    if (s.tiltX || s.tiltY) { const ax = -s.tiltX * Math.PI / 180, ay = s.tiltY * Math.PI / 180, cx = Math.cos(ax), sx = Math.sin(ax), cy = Math.cos(ay), sy = Math.sin(ay); const normal = [sy * cx, -sx, cy * cx], ray = [ux, uy, -FOCAL]; const denom = normal[0] * ray[0] + normal[1] * ray[1] + normal[2] * ray[2]; const t = -(normal[2] * FOCAL) / (Math.abs(denom) > .00001 ? denom : -.00001); if (t <= 0) return [99, 99]; const q = [ray[0] * t, ray[1] * t, FOCAL + ray[2] * t]; ux = q[0] * cy - q[2] * sy; uy = q[0] * sy * sx + q[1] * cx + q[2] * cy * sx; }
    const sn = Math.sin(state.rotation), c = Math.cos(state.rotation); return [c * ux - sn * uy, sn * ux + c * uy]; };
  const render = () => { const [c1, c2, c3] = s.colors.map(v => shiftHue(parse(v), s.hue)); const reveal = state.reveal, back = reveal - 1, grow = 1 + 2.2 * back * back * back + 1.2 * back * back;
    gl.viewport(0, 0, canvas.width, canvas.height); gl.useProgram(program.program); gl.bindVertexArray(vao);
    gl.uniform2f(u.uResolution, canvas.width, canvas.height); gl.uniform1f(u.uTime, state.time); gl.uniform2f(u.uReach, state.reachX, state.reachY); gl.uniform1f(u.uNear, state.near);
    gl.uniform1f(u.uAwake, state.hover * s.hoverIntensity * .18); gl.uniform1f(u.uRotation, state.rotation); gl.uniform3fv(u.uBackground, parse(s.backgroundColor));
    gl.uniform3fv(u.uColor1, c1); gl.uniform3fv(u.uColor2, c2); gl.uniform3fv(u.uColor3, c3); gl.uniform1f(u.uScale, 1 / (s.size * (1 + state.pulse) * (.62 + .38 * grow)));
    gl.uniform1f(u.uWobble, s.wobble); gl.uniform1f(u.uGlow, s.glow); gl.uniform1f(u.uBleed, s.bleed); gl.uniform1f(u.uHighlight, s.highlight);
    gl.uniform2f(u.uEcho, state.echo * .55, state.echo < 1 ? (1 - state.echo) * (1 - state.echo) : 0); gl.uniform1f(u.uSwirl, state.swirl); gl.uniform1f(u.uOrbit, state.orbit);
    const rv = Math.min(1, reveal / .55); gl.uniform1f(u.uReveal, rv * rv * (3 - 2 * rv)); gl.uniform1f(u.uOpacity, s.opacity); gl.uniform1f(u.uTrail, s.trail);
    gl.uniform2f(u.uTilt, -s.tiltX * Math.PI / 180, s.tiltY * Math.PI / 180); gl.drawArrays(gl.TRIANGLES, 0, 3); };
  const frame = now => { raf = 0; if (!visible || document.hidden || !document.body.contains(canvas)) return; const dt = last ? clamp((now - last) / 1000, .0005, .05) : 1 / 60; last = now;
    const motion = reduce ? 0 : 1; const [px, py] = toOrb(pointer.x, pointer.y); const distance = Math.hypot(px, py);
    const region = pointer.inside && motion ? clamp((1.45 - distance) / .4, 0, 1) : 0; const zone = region * region * (3 - 2 * region); const aimed = zone * clamp((distance - .15) / .45, 0, 1); const near = zone > .5;
    const target = s.forceHoverState ? 1 : zone; state.hover += (target - state.hover) * (1 - Math.exp(-dt / .16));
    const reach = .075 * s.hoverIntensity * aimed; const goalX = distance > .0001 ? px / distance * reach : 0, goalY = distance > .0001 ? py / distance * reach : 0;
    state.reachSpeedX += (70 * (goalX - state.reachX) - 7 * state.reachSpeedX) * dt; state.reachSpeedY += (70 * (goalY - state.reachY) - 7 * state.reachSpeedY) * dt; state.reachX += state.reachSpeedX * dt; state.reachY += state.reachSpeedY * dt;
    state.near += (aimed * s.hoverIntensity - state.near) * (1 - Math.exp(-dt / .12));
    const step = dt * s.speed * motion; state.time += step; state.swirl += step * 2 * (1 + state.kick); state.echo = Math.min(1, state.echo + dt / 1.2); if (s.rotateOnHover) state.rotation += dt * .3 * state.hover * motion;
    const aim = Math.atan2(py, px); if (s.followCursor && near && motion) { const delta = Math.atan2(Math.sin(aim - state.orbit), Math.cos(aim - state.orbit)); state.orbit += delta * (1 - Math.exp(-dt * 6)); } else state.orbit -= step;
    state.orbit = Math.atan2(Math.sin(state.orbit), Math.cos(state.orbit)); state.pulseSpeed += (-170 * state.pulse - 11 * state.pulseSpeed) * dt; state.pulse += state.pulseSpeed * dt; state.kick *= Math.exp(-dt * 2.5);
    if (!s.intro || reduce) state.reveal = 1; else if (state.reveal < 1) state.reveal = Math.min(1, state.reveal + dt / INTRO_SECONDS);
    render(); raf = requestAnimationFrame(frame); };
  const wake = () => { if (!raf && visible && !document.hidden) raf = requestAnimationFrame(frame); };
  const resize = () => { const w = Math.max(1, container.clientWidth), h = Math.max(1, container.clientHeight), ratio = Math.min(s.dpr || window.devicePixelRatio || 1, 2); view.width = w; view.height = h; canvas.width = Math.max(1, Math.round(w * ratio)); canvas.height = Math.max(1, Math.round(h * ratio)); render(); wake(); };
  const locate = e => { const r = container.getBoundingClientRect(); pointer.x = e.clientX - r.left; pointer.y = e.clientY - r.top; pointer.inside = pointer.x >= 0 && pointer.y >= 0 && pointer.x <= r.width && pointer.y <= r.height; };
  window.addEventListener("pointermove", e => { locate(e); wake(); }, { passive: true });
  window.addEventListener("pointerdown", e => { locate(e); if (!pointer.inside || !s.clickPulse || reduce) return; const [px, py] = toOrb(pointer.x, pointer.y); if (Math.hypot(px, py) > 1) return; state.pulseSpeed += .9; state.kick = 2.2; state.echo = 0; wake(); }, { passive: true });
  window.addEventListener("pointerup", e => { if (e.pointerType !== "mouse") pointer.inside = false; }, { passive: true });
  document.documentElement.addEventListener("pointerleave", () => { pointer.inside = false; });
  document.addEventListener("visibilitychange", () => { last = 0; wake(); });
  new ResizeObserver(resize).observe(container);
  new IntersectionObserver(es => { visible = es.some(x => x.isIntersecting); if (visible) { last = 0; wake(); } }).observe(container);
  resize();
};
})();
