import * as THREE from 'three';
import land from './land-dots.json';
import birdSvg from '../journey-bird.svg';

const DEG = Math.PI / 180;
const stops = [
  { id: 'thapar', name: 'Patiala', lat: 30.36, lon: 76.36 },
  { id: 'tokyo', name: 'Tokyo', lat: 35.68, lon: 139.69 },
  { id: 'maryland', name: 'Maryland', lat: 38.99, lon: -76.94 },
  { id: 'lincoln', name: 'Lincoln', lat: 40.81, lon: -96.7 },
  { id: 'vancouver', name: 'Vancouver', lat: 49.28, lon: -123.12 }
];

// Colours follow the portfolio: charcoal and pink in dark mode, white and deep pink in light mode.
const palettes = {
  dark: {
    base: '#15151d', light: '#2a2a3b', rim: '#ff5e9f', dots: '#b4b6cc', dotAlpha: 0.78,
    grid: '#ffffff', gridOpacity: 0.07, glow: '#ff5e9f', glowStrength: 0.2,
    route: '#ff5e9f', guide: '#ffffff', guideOpacity: 0.22, pin: '#ff5e9f', pinOff: '#6c6c80'
  },
  light: {
    base: '#eceef4', light: '#ffffff', rim: '#ff5e9f', dots: '#8d93ab', dotAlpha: 0.75,
    grid: '#1a1a1a', gridOpacity: 0.08, glow: '#ff5e9f', glowStrength: 0.13,
    route: '#d6136a', guide: '#1a1a1a', guideOpacity: 0.22, pin: '#d6136a', pinOff: '#b6bacb'
  }
};

const toVec = (lat, lon, radius = 1) => {
  const phi = lat * DEG;
  const lambda = lon * DEG;
  return new THREE.Vector3(Math.cos(phi) * Math.sin(lambda), Math.sin(phi), Math.cos(phi) * Math.cos(lambda)).multiplyScalar(radius);
};

// Along the great circle between two points, lifted off the surface in the middle.
const arcPoint = (a, b, angle, t, lift) => {
  const s = Math.sin(angle);
  const p = a.clone().multiplyScalar(Math.sin((1 - t) * angle) / s).add(b.clone().multiplyScalar(Math.sin(t * angle) / s));
  return p.normalize().multiplyScalar(1.004 + lift * Math.sin(Math.PI * t));
};

// Quaternion that turns the globe so `direction` faces the camera with north kept upward.
const facing = (direction, target = new THREE.Quaternion()) => {
  const z = direction.clone().normalize();
  const x = new THREE.Vector3(0, 1, 0).cross(z).normalize();
  const y = z.clone().cross(x);
  return target.setFromRotationMatrix(new THREE.Matrix4().makeBasis(x, y, z)).invert();
};

const ease = (t) => 0.5 - 0.5 * Math.cos(Math.PI * Math.min(1, Math.max(0, t)));
const smooth = (a, b, v) => { const t = Math.min(1, Math.max(0, (v - a) / (b - a))); return t * t * (3 - 2 * t); };

// Where each label sits relative to its pin, chosen so the North American stops don't collide
const labelOffsets = [
  'translate(14px, -30%)',
  'translate(14px, -30%)',
  'translate(14px, -30%)',
  'translate(-50%, 14px)',
  'translate(calc(-100% - 14px), -30%)'
];

export function startGlobe() {
  const frame = document.querySelector('#globe');
  const status = document.querySelector('#globe-status');
  const toggle = document.querySelector('#globe-toggle');
  const stage = document.querySelector('#globe-stage');
  const dotsHud = [...document.querySelectorAll('.globe-progress i')];
  const pills = [...document.querySelectorAll('.globe-pin')];
  const cards = [...document.querySelectorAll('.map-place')];
  const reducedMotion = window.matchMedia('(prefers-reduced-motion: reduce)');

  let renderer;
  try {
    renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true });
  } catch (error) {
    status.textContent = 'The globe could not load in this browser. Choose a stop below to keep exploring.';
    status.hidden = false;
    return;
  }
  renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
  renderer.setClearColor(0x000000, 0);
  renderer.domElement.setAttribute('aria-hidden', 'true');
  frame.prepend(renderer.domElement);

  const scene = new THREE.Scene();
  const camera = new THREE.PerspectiveCamera(30, 1, 0.1, 50);
  const distance = 4;
  camera.position.set(0, 0, distance);

  const globe = new THREE.Group();
  scene.add(globe);

  // Body, with a soft rim of pink toward the edge
  const bodyUniforms = { uBase: { value: new THREE.Color() }, uLight: { value: new THREE.Color() }, uRim: { value: new THREE.Color() } };
  const body = new THREE.Mesh(
    new THREE.SphereGeometry(0.992, 64, 48),
    new THREE.ShaderMaterial({
      uniforms: bodyUniforms,
      vertexShader: 'varying vec3 vN; varying vec3 vV; void main(){ vec4 mv = modelViewMatrix*vec4(position,1.); vN = normalize(normalMatrix*normal); vV = normalize(-mv.xyz); gl_Position = projectionMatrix*mv; }',
      fragmentShader: 'uniform vec3 uBase; uniform vec3 uLight; uniform vec3 uRim; varying vec3 vN; varying vec3 vV; void main(){ float nd = clamp(dot(vN,vV),0.,1.); float lit = clamp(dot(vN,normalize(vec3(-.45,.6,.75))),0.,1.); vec3 c = mix(uBase,uLight,lit*.55); c = mix(c,uRim,pow(1.-nd,3.)*.16); gl_FragColor = vec4(c,1.); }'
    })
  );
  globe.add(body);

  // Land as dots, faded toward the horizon
  const positions = new Float32Array(land.length / 2 * 3);
  for (let i = 0; i < land.length; i += 2) {
    toVec(land[i], land[i + 1], 1).toArray(positions, i / 2 * 3);
  }
  const dotGeometry = new THREE.BufferGeometry();
  dotGeometry.setAttribute('position', new THREE.BufferAttribute(positions, 3));
  const dotUniforms = { uColor: { value: new THREE.Color() }, uAlpha: { value: 0.6 }, uSize: { value: 3 } };
  const dots = new THREE.Points(dotGeometry, new THREE.ShaderMaterial({
    uniforms: dotUniforms,
    transparent: true,
    depthWrite: false,
    vertexShader: 'uniform float uSize; varying float vFace; void main(){ vec4 mv = modelViewMatrix*vec4(position,1.); vec3 n = normalize(normalMatrix*position); vFace = dot(n,normalize(-mv.xyz)); gl_PointSize = uSize; gl_Position = projectionMatrix*mv; }',
    fragmentShader: 'uniform vec3 uColor; uniform float uAlpha; varying float vFace; void main(){ float d = length(gl_PointCoord-.5); if(d>.5) discard; gl_FragColor = vec4(uColor, uAlpha*smoothstep(.0,.4,vFace)*smoothstep(.5,.38,d)); }'
  }));
  globe.add(dots);

  // Latitude and longitude lines
  const gridMaterial = new THREE.LineBasicMaterial({ transparent: true });
  const gridPoints = (fn) => Array.from({ length: 129 }, (_, i) => fn(i / 128));
  for (let lat = -60; lat <= 60; lat += 30) {
    globe.add(new THREE.Line(new THREE.BufferGeometry().setFromPoints(gridPoints((t) => toVec(lat, t * 360 - 180, 0.996))), gridMaterial));
  }
  for (let lon = -180; lon < 180; lon += 30) {
    globe.add(new THREE.Line(new THREE.BufferGeometry().setFromPoints(gridPoints((t) => toVec(t * 170 - 85, lon, 0.996))), gridMaterial));
  }

  // Glow around the edge
  const glowUniforms = { uColor: { value: new THREE.Color() }, uStrength: { value: 0.5 } };
  scene.add(new THREE.Mesh(
    new THREE.SphereGeometry(1.16, 48, 32),
    new THREE.ShaderMaterial({
      uniforms: glowUniforms,
      side: THREE.BackSide,
      transparent: true,
      depthWrite: false,
      vertexShader: 'varying vec3 vN; void main(){ vN = normalize(normalMatrix*normal); gl_Position = projectionMatrix*modelViewMatrix*vec4(position,1.); }',
      fragmentShader: 'uniform vec3 uColor; uniform float uStrength; varying vec3 vN; void main(){ float i = pow(max(0.,.7-dot(vN,vec3(0.,0.,1.))),3.2); gl_FragColor = vec4(uColor, clamp(i*uStrength,0.,1.)); }'
    })
  ));

  // Route: a faint dashed guide, plus a bright trail that draws as the bird flies
  const vectors = stops.map((stop) => toVec(stop.lat, stop.lon));
  const guideMaterial = new THREE.LineDashedMaterial({ dashSize: 0.025, gapSize: 0.02, transparent: true });
  const trailMaterial = new THREE.MeshBasicMaterial({ transparent: true });
  const legs = vectors.slice(1).map((end, i) => {
    const start = vectors[i];
    const angle = start.angleTo(end);
    const lift = 0.03 + 0.09 * (angle / Math.PI);
    const points = Array.from({ length: 65 }, (_, k) => arcPoint(start, end, angle, k / 64, lift));
    const guide = new THREE.Line(new THREE.BufferGeometry().setFromPoints(points), guideMaterial);
    guide.computeLineDistances();
    globe.add(guide);
    const tube = new THREE.TubeGeometry(new THREE.CatmullRomCurve3(points), 64, 0.0065, 5, false);
    const trail = new THREE.Mesh(tube, trailMaterial);
    trail.frustumCulled = false;
    globe.add(trail);
    return { start, end, angle, lift, trail, indexCount: tube.index.count };
  });

  // Pins that light up once the bird has arrived
  const pins = stops.map((stop, i) => {
    const pin = new THREE.Group();
    pin.position.copy(vectors[i]).multiplyScalar(1.003);
    pin.lookAt(vectors[i].clone().multiplyScalar(2));
    const core = new THREE.Mesh(new THREE.CircleGeometry(0.02, 24), new THREE.MeshBasicMaterial({ transparent: true }));
    const ring = new THREE.Mesh(new THREE.RingGeometry(0.032, 0.04, 40), new THREE.MeshBasicMaterial({ transparent: true, side: THREE.DoubleSide }));
    pin.add(core, ring);
    globe.add(pin);
    return { core, ring };
  });

  // The liver bird flies above the surface. The SVG is inlined so the texture loads from file:// too.
  const birdMaterial = new THREE.SpriteMaterial({ transparent: true, opacity: 0, depthWrite: false });
  const bird = new THREE.Sprite(birdMaterial);
  bird.center.set(0.5, -0.1);
  bird.scale.set(0.22, 0.23, 1);
  bird.visible = false;
  globe.add(bird);
  const birdImage = new Image();
  birdImage.onload = () => {
    const canvas = document.createElement('canvas');
    canvas.width = 220;
    canvas.height = 230;
    canvas.getContext('2d').drawImage(birdImage, 0, 0, 220, 230);
    birdMaterial.map = new THREE.CanvasTexture(canvas);
    birdMaterial.map.colorSpace = THREE.SRGBColorSpace;
    birdMaterial.needsUpdate = true;
    bird.visible = true;
  };
  birdImage.src = birdSvg;

  // Timeline: rest at the first stop, fly each leg (longer legs take longer), rest at each stop
  const START_HOLD = 1;
  const STOP_HOLD = 1.1;
  const END_HOLD = 2.8;
  let clock = START_HOLD;
  const timing = legs.map((leg) => {
    const duration = 1.5 + leg.angle * 1.5;
    const from = clock;
    clock += duration;
    const timed = { from, to: clock };
    clock += STOP_HOLD;
    return timed;
  });
  const total = timing[timing.length - 1].to + END_HOLD;
  clock = 0;

  // Globe orientation
  const orientation = new THREE.Quaternion();
  const target = new THREE.Quaternion();
  facing(vectors[0], orientation);
  globe.quaternion.copy(orientation);

  let playing = !reducedMotion.matches;
  let hovered = null;
  let dragging = false;
  let idleUntil = 0;
  let visible = true;
  let lastTime = performance.now();
  let lastStage = '';

  const palette = () => palettes[document.documentElement.getAttribute('data-theme') === 'light' ? 'light' : 'dark'];
  let colours = palette();
  const applyTheme = () => {
    colours = palette();
    bodyUniforms.uBase.value.set(colours.base);
    bodyUniforms.uLight.value.set(colours.light);
    bodyUniforms.uRim.value.set(colours.rim);
    dotUniforms.uColor.value.set(colours.dots);
    dotUniforms.uAlpha.value = colours.dotAlpha;
    gridMaterial.color.set(colours.grid);
    gridMaterial.opacity = colours.gridOpacity;
    glowUniforms.uColor.value.set(colours.glow);
    glowUniforms.uStrength.value = colours.glowStrength;
    guideMaterial.color.set(colours.guide);
    guideMaterial.opacity = colours.guideOpacity;
    trailMaterial.color.set(colours.route);
  };
  applyTheme();
  new MutationObserver(applyTheme).observe(document.documentElement, { attributes: true, attributeFilter: ['data-theme'] });

  const resize = () => {
    const { width, height } = frame.getBoundingClientRect();
    const aspect = width / height;
    camera.aspect = aspect;
    camera.fov = 2 * Math.atan(Math.max(1, 1 / aspect) / (0.86 * Math.sqrt(distance * distance - 1))) / DEG;
    camera.updateProjectionMatrix();
    renderer.setSize(width, height, false);
    dotUniforms.uSize.value = Math.max(2.4, Math.min(width, height) / 190) * renderer.getPixelRatio();
  };
  new ResizeObserver(resize).observe(frame);
  resize();

  // Drag to spin the globe by hand
  let last = null;
  const drag = new THREE.Quaternion();
  const axisX = new THREE.Vector3(1, 0, 0);
  const axisY = new THREE.Vector3(0, 1, 0);
  renderer.domElement.style.touchAction = 'pan-y';
  frame.addEventListener('pointerdown', (event) => {
    if (event.target.closest('.globe-pin, button, a')) return;
    dragging = true;
    last = { x: event.clientX, y: event.clientY };
    frame.setPointerCapture(event.pointerId);
    frame.classList.add('is-dragging');
  });
  frame.addEventListener('pointermove', (event) => {
    if (!dragging) return;
    const rotateY = (event.clientX - last.x) * 0.006;
    const rotateX = (event.clientY - last.y) * 0.006;
    last = { x: event.clientX, y: event.clientY };
    drag.setFromAxisAngle(axisY, rotateY).multiply(new THREE.Quaternion().setFromAxisAngle(axisX, rotateX));
    globe.quaternion.premultiply(drag);
    orientation.copy(globe.quaternion);
  });
  const release = () => {
    if (!dragging) return;
    dragging = false;
    idleUntil = performance.now() + 2500;
    frame.classList.remove('is-dragging');
  };
  frame.addEventListener('pointerup', release);
  frame.addEventListener('pointercancel', release);

  // Peek at a stop while hovering or focusing its card or pin
  const peek = (index) => () => { hovered = index; };
  const unpeek = () => { hovered = null; };
  [...cards, ...pills].forEach((element, i) => {
    const index = i % stops.length;
    element.addEventListener('mouseenter', peek(index));
    element.addEventListener('focus', peek(index));
    element.addEventListener('mouseleave', unpeek);
    element.addEventListener('blur', unpeek);
  });

  toggle.hidden = reducedMotion.matches;
  toggle.addEventListener('click', () => {
    playing = !playing;
    toggle.textContent = playing ? 'Pause animation' : 'Play animation';
  });
  reducedMotion.addEventListener('change', () => {
    playing = !reducedMotion.matches;
    toggle.hidden = reducedMotion.matches;
    toggle.textContent = 'Pause animation';
  });

  const birdAt = (time) => {
    let leg = -1;
    let progress = 0;
    for (let i = 0; i < timing.length; i += 1) {
      if (time >= timing[i].from && time < timing[i].to) {
        leg = i;
        progress = ease((time - timing[i].from) / (timing[i].to - timing[i].from));
      }
    }
    if (leg >= 0) {
      const { start, end, angle, lift } = legs[leg];
      return { position: arcPoint(start, end, angle, progress, lift), flying: true, leg, progress };
    }
    let at = 0;
    timing.forEach((item, i) => { if (time >= item.to) at = i + 1; });
    return { position: vectors[at].clone().multiplyScalar(1.004), flying: false, at };
  };

  const pointer = new THREE.Vector3();
  const render = (now) => {
    const delta = Math.min((now - lastTime) / 1000, 0.05);
    lastTime = now;
    const peeking = hovered !== null;
    if (playing && !peeking && !dragging) {
      clock += delta;
      if (clock >= total) clock = 0;
    }
    const staticView = reducedMotion.matches;
    const state = staticView ? { position: vectors[hovered ?? 0].clone().multiplyScalar(1.004), flying: false, at: hovered ?? 0 } : birdAt(clock);
    const shownTime = staticView ? total : clock;

    // Trails and pins
    legs.forEach((leg, i) => {
      const progress = staticView ? 1 : Math.min(1, Math.max(0, (clock - timing[i].from) / (timing[i].to - timing[i].from)));
      const eased = staticView ? 1 : ease(progress);
      leg.trail.geometry.setDrawRange(0, Math.ceil(eased * 64) * 30);
    });
    const fade = staticView ? 1 : 1 - smooth(total - 0.6, total, shownTime);
    trailMaterial.opacity = fade;
    birdMaterial.opacity = staticView ? 1 : fade * smooth(0, 0.4, clock);
    const reached = staticView ? stops.length : 1 + timing.filter((item) => shownTime >= item.to).length;
    pins.forEach((pin, i) => {
      const on = staticView ? true : i < reached && fade > 0.3;
      const current = !state.flying && state.at === i && !staticView;
      pin.core.material.color.set(on ? colours.pin : colours.pinOff);
      pin.core.material.opacity = on ? 1 : 0.8;
      pin.ring.material.color.set(on ? colours.pin : colours.pinOff);
      const pulse = current ? (now / 1000 * 0.9) % 1 : 0;
      pin.ring.scale.setScalar(current ? 1 + pulse * 1.6 : 1);
      pin.ring.material.opacity = current ? 0.9 * (1 - pulse) : on ? 0.5 : 0.35;
    });

    // Bird
    bird.position.copy(state.position);
    const bob = state.flying ? Math.sin(now / 90) * 0.012 : Math.sin(now / 420) * 0.006;
    bird.scale.set(0.22, 0.23 + bob, 1);

    // Globe follows the bird, or the stop being peeked at, unless the visitor is steering
    const steering = dragging || now < idleUntil;
    if (!steering && (playing || peeking) && !staticView) {
      facing(peeking ? vectors[hovered] : state.position, target);
      orientation.slerp(target, 1 - Math.exp(-delta * (peeking ? 5 : 3.2)));
      globe.quaternion.copy(orientation);
    } else if (staticView && peeking && !steering) {
      facing(vectors[hovered], target);
      orientation.copy(target);
      globe.quaternion.copy(orientation);
    }

    // Labels follow their pins and hide on the far side
    pills.forEach((pill, i) => {
      pointer.copy(vectors[i]).applyQuaternion(globe.quaternion);
      const facingCamera = smooth(1 / distance + 0.02, 1 / distance + 0.22, pointer.z);
      const screen = pointer.clone().project(camera);
      const x = (screen.x * 0.5 + 0.5) * frame.clientWidth;
      const y = (-screen.y * 0.5 + 0.5) * frame.clientHeight;
      pill.style.transform = `translate(${x.toFixed(1)}px, ${y.toFixed(1)}px) ${labelOffsets[i]}`;
      pill.style.opacity = facingCamera.toFixed(2);
      pill.style.pointerEvents = facingCamera > 0.6 ? 'auto' : 'none';
      pill.classList.toggle('is-current', !staticView && !state.flying && state.at === i);
      pill.classList.toggle('is-reached', i < reached);
    });
    dotsHud.forEach((dot, i) => dot.classList.toggle('is-on', i < reached));
    const label = staticView ? 'All five stops' : state.flying ? `${stops[state.leg].name} → ${stops[state.leg + 1].name}` : `At ${stops[state.at].name}`;
    if (label !== lastStage) {
      stage.textContent = label;
      lastStage = label;
    }

    renderer.render(scene, camera);
  };

  const run = () => { lastTime = performance.now(); renderer.setAnimationLoop(render); };
  const halt = () => renderer.setAnimationLoop(null);
  new IntersectionObserver(([entry]) => {
    visible = entry.isIntersecting;
    if (visible && !document.hidden) run(); else halt();
  }).observe(frame);
  document.addEventListener('visibilitychange', () => { if (document.hidden) halt(); else if (visible) run(); });
  run();
}
