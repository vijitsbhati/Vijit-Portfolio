import * as THREE from 'three';

// Per-place sky, light and drifting particles. Colours are chosen for the time of day of each memory.
export const atmospheres = {
  thapar: {
    sky: ['#6fb1e0', '#bfe0ee', '#fff1d0'], cloud: 'rgba(255,255,255,.85)', glow: null,
    hemi: [0xfff5dc, 0x7d927e, 1.6], sun: [0xffe6c6, 2.2], sunPos: [-5, 12, 8], fill: 0xd0e7f2, target: 1,
    particles: { color: '#ffc43d', count: 28, size: 0.16, speed: 0.22, sway: 0.4, shape: 'petal' }
  },
  tokyo: {
    sky: ['#5a68ad', '#ee9fa8', '#ffd7a4'], cloud: 'rgba(255,205,200,.75)', glow: [0.18, '#ffd29a'],
    hemi: [0xffd9d0, 0x7e6f8a, 1.4], sun: [0xffb27a, 2.0], sunPos: [-8, 8, 6], fill: 0xa9b8ff, target: 1.8,
    particles: { color: '#ffb7c5', count: 80, size: 0.2, speed: 0.35, sway: 0.6, shape: 'petal' }
  },
  maryland: {
    sky: ['#74b1dc', '#c7e3f1', '#fdecc8'], cloud: 'rgba(255,255,255,.9)', glow: null,
    hemi: [0xfff0d6, 0x7a8a6a, 1.55], sun: [0xffe3b0, 2.3], sunPos: [-6, 12, 7], fill: 0xcfe2f2, target: 1.4,
    particles: { color: '#e8872b', count: 45, size: 0.2, speed: 0.4, sway: 0.7, shape: 'petal' }
  },
  lincoln: {
    sky: ['#84bbe2', '#d5e6e8', '#ffe2a0'], cloud: 'rgba(255,248,230,.9)', glow: [0.7, '#ffe2a0'],
    hemi: [0xfff0cc, 0x8a8a5a, 1.5], sun: [0xffcf80, 2.4], sunPos: [-9, 9, 6], fill: 0xd8e6ee, target: 1.8,
    particles: { color: '#fff0b0', count: 40, size: 0.12, speed: -0.12, sway: 0.5, shape: 'dot' }
  },
  vancouver: {
    sky: ['#2f3b6b', '#c46d90', '#f9b88a'], cloud: 'rgba(255,170,160,.55)', glow: [0.3, '#ffb27a'],
    hemi: [0xb8a8d8, 0x56677a, 1.25], sun: [0xff9c6e, 1.7], sunPos: [-9, 7, 7], fill: 0x8aa0d8, target: 1.3,
    particles: { color: '#ffffff', count: 26, size: 0.1, speed: 0.12, sway: 0.5, shape: 'dot' }
  }
};

function seeded(seed) {
  let state = seed;
  return () => {
    state = (state * 1664525 + 1013904223) % 4294967296;
    return state / 4294967296;
  };
}

export function createSky(config) {
  const canvas = document.createElement('canvas');
  canvas.width = 1024;
  canvas.height = 512;
  const ctx = canvas.getContext('2d');
  const gradient = ctx.createLinearGradient(0, 0, 0, canvas.height);
  gradient.addColorStop(0, config.sky[0]);
  gradient.addColorStop(0.5, config.sky[1]);
  gradient.addColorStop(1, config.sky[2]);
  ctx.fillStyle = gradient;
  ctx.fillRect(0, 0, canvas.width, canvas.height);
  if (config.glow) {
    const x = config.glow[0] * canvas.width;
    const glow = ctx.createRadialGradient(x, 245, 4, x, 245, 190);
    glow.addColorStop(0, config.glow[1]);
    glow.addColorStop(1, 'rgba(255,255,255,0)');
    ctx.fillStyle = glow;
    ctx.fillRect(0, 0, canvas.width, canvas.height);
  }
  const random = seeded(7);
  ctx.fillStyle = config.cloud;
  for (let i = 0; i < 16; i += 1) {
    const cx = random() * canvas.width;
    const cy = 120 + random() * 110;
    for (let k = 0; k < 6; k += 1) {
      ctx.beginPath();
      ctx.ellipse((cx + k * 26) % canvas.width, cy + (k % 2) * 7, 38 + random() * 20, 12 + random() * 6, 0, 0, Math.PI * 2);
      ctx.fill();
    }
  }
  const texture = new THREE.CanvasTexture(canvas);
  texture.colorSpace = THREE.SRGBColorSpace;
  return texture;
}

// ---- Procedural textures, painted on a canvas and projected from world space so they never stretch.
function paint(size, draw) {
  const canvas = document.createElement('canvas');
  canvas.width = size;
  canvas.height = size;
  draw(canvas.getContext('2d'), size);
  return canvas;
}

function shade(hex, amount) {
  const value = parseInt(hex, 16);
  const channel = (shift) => Math.max(0, Math.min(255, Math.round(((value >> shift) & 255) * (1 + amount))));
  return `rgb(${channel(16)},${channel(8)},${channel(0)})`;
}

const makers = {
  brick: (hex) => ({
    scale: 1,
    canvas: paint(256, (ctx, size) => {
      const random = seeded(3);
      ctx.fillStyle = '#d9ccb6';
      ctx.fillRect(0, 0, size, size);
      for (let row = 0; row < 8; row += 1) {
        for (let col = -1; col < 4; col += 1) {
          ctx.fillStyle = shade(hex, (random() - 0.5) * 0.28);
          ctx.fillRect(col * 64 + (row % 2) * 32 + 2, row * 32 + 2, 60, 28);
        }
      }
    })
  }),
  tiles: (hex) => ({
    scale: 1,
    canvas: paint(256, (ctx, size) => {
      const random = seeded(5);
      for (let x = 0; x < 2; x += 1) {
        for (let y = 0; y < 2; y += 1) {
          ctx.fillStyle = shade(hex, (random() - 0.5) * 0.08);
          ctx.fillRect(x * 128, y * 128, 128, 128);
        }
      }
      ctx.strokeStyle = shade(hex, -0.14);
      ctx.lineWidth = 3;
      ctx.strokeRect(1, 1, size - 2, size - 2);
      ctx.beginPath();
      ctx.moveTo(128, 0); ctx.lineTo(128, size);
      ctx.moveTo(0, 128); ctx.lineTo(size, 128);
      ctx.stroke();
    })
  }),
  grass: (hex) => ({
    scale: 3,
    canvas: paint(256, (ctx, size) => {
      const random = seeded(9);
      ctx.fillStyle = shade(hex, 0);
      ctx.fillRect(0, 0, size, size);
      for (let i = 0; i < 900; i += 1) {
        ctx.strokeStyle = shade(hex, (random() - 0.45) * 0.22);
        ctx.lineWidth = 1.5;
        const x = random() * size;
        const y = random() * size;
        ctx.beginPath();
        ctx.moveTo(x, y);
        ctx.lineTo(x + (random() - 0.5) * 4, y - 3 - random() * 6);
        ctx.stroke();
      }
    })
  }),
  wood: (hex) => ({
    scale: 1,
    canvas: paint(256, (ctx, size) => {
      const random = seeded(11);
      for (let plank = 0; plank < 4; plank += 1) {
        ctx.fillStyle = shade(hex, (random() - 0.5) * 0.16);
        ctx.fillRect(0, plank * 64, size, 64);
        for (let i = 0; i < 10; i += 1) {
          ctx.strokeStyle = shade(hex, -0.12 - random() * 0.1);
          ctx.lineWidth = 1;
          const y = plank * 64 + random() * 60 + 2;
          ctx.beginPath();
          ctx.moveTo(0, y);
          ctx.bezierCurveTo(80, y + random() * 4 - 2, 170, y + random() * 4 - 2, size, y);
          ctx.stroke();
        }
        ctx.fillStyle = shade(hex, -0.3);
        ctx.fillRect(0, plank * 64, size, 2);
      }
    })
  }),
  asphalt: (hex) => ({
    scale: 2,
    canvas: paint(256, (ctx, size) => {
      const random = seeded(13);
      ctx.fillStyle = shade(hex, 0);
      ctx.fillRect(0, 0, size, size);
      for (let i = 0; i < 1400; i += 1) {
        ctx.fillStyle = shade(hex, (random() - 0.5) * 0.4);
        ctx.fillRect(random() * size, random() * size, 2, 2);
      }
    })
  }),
  water: (hex) => ({
    scale: 3,
    animated: true,
    canvas: paint(256, (ctx, size) => {
      const random = seeded(17);
      ctx.fillStyle = shade(hex, 0);
      ctx.fillRect(0, 0, size, size);
      ctx.lineCap = 'round';
      for (let i = 0; i < 26; i += 1) {
        ctx.strokeStyle = `rgba(255,255,255,${0.12 + random() * 0.16})`;
        ctx.lineWidth = 2;
        const x = random() * size;
        const y = random() * size;
        ctx.beginPath();
        ctx.moveTo(x, y);
        ctx.quadraticCurveTo(x + 14, y - 5, x + 30, y);
        ctx.stroke();
      }
    })
  })
};

const materialTextures = {
  'Red brick': 'brick', 'Brick red': 'brick',
  Grass: 'grass', Paving: 'tiles', Sandstone: 'tiles',
  Wood: 'wood', 'Bench wood': 'wood',
  Asphalt: 'asphalt', Water: 'water', 'Reflecting pool': 'water'
};

function projectUVs(mesh, scale) {
  const geometry = mesh.geometry;
  const position = geometry.attributes.position;
  const normal = geometry.attributes.normal;
  if (!position || !normal) return;
  mesh.updateWorldMatrix(true, false);
  const normalMatrix = new THREE.Matrix3().getNormalMatrix(mesh.matrixWorld);
  const point = new THREE.Vector3();
  const direction = new THREE.Vector3();
  const uv = new Float32Array(position.count * 2);
  for (let i = 0; i < position.count; i += 1) {
    point.fromBufferAttribute(position, i).applyMatrix4(mesh.matrixWorld);
    direction.fromBufferAttribute(normal, i).applyMatrix3(normalMatrix);
    const ax = Math.abs(direction.x);
    const ay = Math.abs(direction.y);
    const az = Math.abs(direction.z);
    let u;
    let v;
    if (ay >= ax && ay >= az) { u = point.x; v = point.z; }
    else if (ax >= az) { u = point.z; v = point.y; }
    else { u = point.x; v = point.y; }
    uv[i * 2] = u / scale;
    uv[i * 2 + 1] = v / scale;
  }
  geometry.setAttribute('uv', new THREE.BufferAttribute(uv, 2));
}

export function applyTextures(root, renderer) {
  const cache = new Map();
  const animated = [];
  root.traverse((object) => {
    if (!object.isMesh) return;
    const material = object.material;
    const kind = materialTextures[material.name];
    if (!kind) return;
    if (!cache.has(material)) {
      const made = makers[kind](material.color.getHexString());
      const texture = new THREE.CanvasTexture(made.canvas);
      texture.colorSpace = THREE.SRGBColorSpace;
      texture.wrapS = THREE.RepeatWrapping;
      texture.wrapT = THREE.RepeatWrapping;
      texture.anisotropy = Math.min(4, renderer.capabilities.getMaxAnisotropy());
      material.map = texture;
      material.color.set(0xffffff);
      material.needsUpdate = true;
      cache.set(material, made.scale);
      if (made.animated) animated.push(texture);
    }
    projectUVs(object, cache.get(material));
  });
  return animated;
}

// ---- Drifting petals, leaves, pollen
function particleSprite(config) {
  const canvas = paint(64, (ctx, size) => {
    ctx.translate(size / 2, size / 2);
    if (config.shape === 'petal') {
      ctx.rotate(-0.6);
      ctx.fillStyle = config.color;
      ctx.beginPath();
      ctx.ellipse(0, 0, 24, 13, 0, 0, Math.PI * 2);
      ctx.fill();
    } else {
      const gradient = ctx.createRadialGradient(0, 0, 0, 0, 0, 26);
      gradient.addColorStop(0, config.color);
      gradient.addColorStop(1, 'rgba(255,255,255,0)');
      ctx.fillStyle = gradient;
      ctx.beginPath();
      ctx.arc(0, 0, 26, 0, Math.PI * 2);
      ctx.fill();
    }
  });
  const texture = new THREE.CanvasTexture(canvas);
  texture.colorSpace = THREE.SRGBColorSpace;
  return texture;
}

export function createParticles(config) {
  if (!config) return null;
  const random = seeded(23);
  const positions = new Float32Array(config.count * 3);
  const seeds = new Float32Array(config.count);
  for (let i = 0; i < config.count; i += 1) {
    positions[i * 3] = (random() - 0.5) * 16;
    positions[i * 3 + 1] = random() * 7;
    positions[i * 3 + 2] = (random() - 0.5) * 12;
    seeds[i] = random() * 10;
  }
  const geometry = new THREE.BufferGeometry();
  geometry.setAttribute('position', new THREE.BufferAttribute(positions, 3));
  const points = new THREE.Points(geometry, new THREE.PointsMaterial({
    map: particleSprite(config), size: config.size * 4, transparent: true, depthWrite: false, opacity: 0.9, sizeAttenuation: true
  }));
  points.frustumCulled = false;
  points.userData.update = (delta, time) => {
    for (let i = 0; i < config.count; i += 1) {
      positions[i * 3 + 1] -= config.speed * delta;
      positions[i * 3] += Math.sin(time * 0.8 + seeds[i]) * config.sway * delta;
      positions[i * 3 + 2] += Math.cos(time * 0.6 + seeds[i]) * config.sway * 0.5 * delta;
      if (positions[i * 3 + 1] < 0) positions[i * 3 + 1] = 7;
      if (positions[i * 3 + 1] > 7) positions[i * 3 + 1] = 0;
    }
    geometry.attributes.position.needsUpdate = true;
  };
  return points;
}
