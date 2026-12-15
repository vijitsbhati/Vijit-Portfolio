import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';
import globeModel from './globe.glb';

const DEG = Math.PI / 180;
// Positions come from the Pin_n objects in globe.glb, which create_globe.py places at these coordinates.
const stops = [
  { id: 'thapar', name: 'Patiala' },
  { id: 'tokyo', name: 'Tokyo' },
  { id: 'maryland', name: 'Maryland' },
  { id: 'lincoln', name: 'Lincoln' },
  { id: 'vancouver', name: 'Vancouver' }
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

export async function startGlobe() {
  const frame = document.querySelector('#globe');
  const status = document.querySelector('#globe-status');
  const toggle = document.querySelector('#globe-toggle');
  const stage = document.querySelector('#globe-stage');
  const dotsHud = [...document.querySelectorAll('.globe-progress i')];
  const pills = [...document.querySelectorAll('.globe-pin')];
  const cards = [...document.querySelectorAll('.map-place')];
  const reducedMotion = window.matchMedia('(prefers-reduced-motion: reduce)');
  const fail = () => {
    status.textContent = 'The globe could not load in this browser. Choose a stop below to keep exploring.';
    status.hidden = false;
  };

  let renderer;
  try {
    renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true });
  } catch (error) {
    fail();
    return;
  }
  renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
  renderer.setClearColor(0x000000, 0);
  renderer.outputColorSpace = THREE.SRGBColorSpace;
  renderer.domElement.setAttribute('aria-hidden', 'true');
  frame.prepend(renderer.domElement);

  let gltf;
  try {
    gltf = await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).loadAsync(globeModel);
  } catch (error) {
    console.error('Unable to load the globe model:', error);
    fail();
    return;
  }
  const part = (name) => {
    const object = gltf.scene.getObjectByName(name);
    if (!object) throw new Error(`globe.glb is missing ${name}`);
    return object;
  };

  const scene = new THREE.Scene();
  const camera = new THREE.PerspectiveCamera(30, 1, 0.1, 50);
  const distance = 4;
  camera.position.set(0, 0, distance);

  // Light for the bird; the globe itself is shaded by the materials below
  scene.add(new THREE.HemisphereLight(0xffffff, 0x6b6b88, 1.0));
  const key = new THREE.DirectionalLight(0xffffff, 1.5);
  key.position.set(-2.5, 3, 5);
  scene.add(key);

  const globe = new THREE.Group();
  globe.add(gltf.scene);
  scene.add(globe);

  // Body, with a soft rim of pink toward the edge
  const bodyUniforms = { uBase: { value: new THREE.Color() }, uLight: { value: new THREE.Color() }, uRim: { value: new THREE.Color() } };
  part('Globe_Body').material = new THREE.ShaderMaterial({
    uniforms: bodyUniforms,
    vertexShader: 'varying vec3 vN; varying vec3 vV; void main(){ vec4 mv = modelViewMatrix*vec4(position,1.); vN = normalize(normalMatrix*normal); vV = normalize(-mv.xyz); gl_Position = projectionMatrix*mv; }',
    fragmentShader: 'uniform vec3 uBase; uniform vec3 uLight; uniform vec3 uRim; varying vec3 vN; varying vec3 vV; void main(){ float nd = clamp(dot(vN,vV),0.,1.); float lit = clamp(dot(vN,normalize(vec3(-.45,.6,.75))),0.,1.); vec3 c = mix(uBase,uLight,lit*.55); c = mix(c,uRim,pow(1.-nd,3.)*.16); gl_FragColor = vec4(c,1.); }'
  });

  // Land dots, faded toward the horizon
  const dotUniforms = { uColor: { value: new THREE.Color() }, uAlpha: { value: 0.6 } };
  const dots = part('Land_Dots');
  dots.material = new THREE.ShaderMaterial({
    uniforms: dotUniforms,
    transparent: true,
    depthWrite: false,
    side: THREE.DoubleSide,
    vertexShader: 'varying float vFace; void main(){ vec4 mv = modelViewMatrix*vec4(position,1.); vec3 n = normalize(normalMatrix*position); vFace = dot(n,normalize(-mv.xyz)); gl_Position = projectionMatrix*mv; }',
    fragmentShader: 'uniform vec3 uColor; uniform float uAlpha; varying float vFace; void main(){ gl_FragColor = vec4(uColor, uAlpha*smoothstep(.0,.4,vFace)); }'
  });

  // Latitude and longitude lines
  const gridMaterial = new THREE.MeshBasicMaterial({ transparent: true, depthWrite: false, side: THREE.DoubleSide });
  part('Graticule').material = gridMaterial;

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
  const pinObjects = stops.map((_, i) => part(`Pin_${i}`));
  const vectors = pinObjects.map((pin) => pin.position.clone().normalize());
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
  const pins = stops.map((_, i) => {
    const core = part(`PinCore_${i}`);
    const ring = part(`PinRing_${i}`);
    core.material = new THREE.MeshBasicMaterial({ transparent: true, side: THREE.DoubleSide });
    ring.material = new THREE.MeshBasicMaterial({ transparent: true, side: THREE.DoubleSide });
    return { core, ring };
  });

  // The liver bird, in her Liverpool jersey, comes straight from the Blender file
  const bird = part('LiverBird');
  const leftWing = part('WingLeft');
  const rightWing = part('WingRight');
  const BIRD_SCALE = 0.16;
  bird.traverse((object) => { object.frustumCulled = false; });
  bird.scale.setScalar(BIRD_SCALE);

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

  // Direction of travel in globe space: along the arc while flying, toward the next stop while resting
  const headingAt = (state) => {
    if (state.flying) {
      const { start, end, angle, lift } = legs[state.leg];
      const ahead = arcPoint(start, end, angle, Math.min(1, state.progress + 0.03), lift);
      return ahead.sub(arcPoint(start, end, angle, Math.max(0, state.progress - 0.03), lift));
    }
    return state.at < stops.length - 1 ? vectors[state.at + 1].clone() : new THREE.Vector3();
  };

  // The bird stands on the surface leaning toward the viewer, and turns toward where she is heading
  const LEAN = 62 * DEG;
  const screenUp = new THREE.Vector3(0, 1, 0);
  const birdBasis = new THREE.Matrix4();
  const birdWorld = new THREE.Quaternion();
  const placeBird = (state, now, appear, animate) => {
    const quaternion = globe.quaternion;
    const normal = state.position.clone().normalize();
    const heading = headingAt(state);
    heading.addScaledVector(normal, -heading.dot(normal));

    const normalWorld = normal.clone().applyQuaternion(quaternion);
    const toCamera = camera.position.clone().sub(state.position.clone().applyQuaternion(quaternion)).normalize();
    const lean = screenUp.clone().addScaledVector(normalWorld, -screenUp.dot(normalWorld));
    const up = normalWorld.clone();
    if (lean.lengthSq() > 1e-4) up.multiplyScalar(Math.cos(LEAN)).addScaledVector(lean.normalize(), Math.sin(LEAN)).normalize();

    const forward = toCamera.clone().addScaledVector(up, -toCamera.dot(up)).normalize();
    if (heading.lengthSq() > 1e-8) {
      const turn = heading.applyQuaternion(quaternion).normalize();
      turn.addScaledVector(up, -turn.dot(up));
      forward.addScaledVector(turn, 0.85);
    }
    forward.addScaledVector(up, -forward.dot(up));
    if (forward.lengthSq() < 1e-6) forward.set(0, 0, 1);
    forward.normalize();

    birdBasis.makeBasis(new THREE.Vector3().crossVectors(up, forward), up, forward);
    birdWorld.setFromRotationMatrix(birdBasis);
    bird.quaternion.copy(quaternion).invert().multiply(birdWorld);

    const hop = animate && state.flying ? Math.abs(Math.sin(now / 105)) * 0.012 : 0;
    bird.position.copy(state.position).addScaledVector(normal, hop);
    bird.scale.setScalar(Math.max(0.001, BIRD_SCALE * appear));

    const flap = !animate ? 0 : state.flying ? Math.sin(now / 55) * 0.55 : Math.sin(now / 520) * 0.05;
    leftWing.rotation.z = flap;
    rightWing.rotation.z = -flap;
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
    const appear = staticView ? 1 : fade * smooth(0, 0.4, clock);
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

    // Bird, placed after the globe has turned so she faces the viewer this frame
    placeBird(state, now, appear, playing && !staticView);

    // Labels follow their pins and hide on the far side
    pills.forEach((pill, i) => {
      pointer.copy(vectors[i]).applyQuaternion(globe.quaternion);
      const facingCamera = smooth(1 / distance + 0.02, 1 / distance + 0.22, pointer.z);
      const screen = pointer.clone().project(camera);
      const x = (screen.x * 0.5 + 0.5) * frame.clientWidth;
      const y = (-screen.y * 0.5 + 0.5) * frame.clientHeight;
      const resting = !staticView && !state.flying && state.at === i;
      const offset = resting || (staticView && hovered === i) ? 'translate(-50%, 22px)' : labelOffsets[i];
      pill.style.transform = `translate(${x.toFixed(1)}px, ${y.toFixed(1)}px) ${offset}`;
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
  frame.dataset.ready = 'true';
  run();
}
