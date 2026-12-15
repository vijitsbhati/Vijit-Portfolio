import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';
import { atmospheres, createSky, applyTextures, createParticles } from './look.js';

const order = ['thapar', 'tokyo', 'maryland', 'lincoln', 'vancouver'];
const places = {
  thapar: {
    name: 'Patiala', location: 'THAPAR UNIVERSITY · INDIA', intro: 'Meet a little bird at the start of my journey.',
    objects: [
      { name: 'CampusNotes', button: 'Visit the notebook', title: 'The campus notebook', text: 'I studied computer science at Thapar University, earning a Bachelor of Engineering.' },
      { name: 'GardenFlowers', button: 'Visit the flowers', title: 'The campus garden', text: 'The bird found some flowers on the way across campus.' }
    ]
  },
  tokyo: {
    name: 'Tokyo', location: 'TOKYO · JAPAN', intro: 'A first job in front-end and a growing interest in design.',
    objects: [
      { name: 'WorkDesk', button: 'Visit the work desk', title: 'First job in Tokyo', text: 'In 2014, I joined Hikari Tsushin as a front-end engineer. I worked on web products and the front end of a CRM system.' },
      { name: 'TokyoDesign', button: 'Open the design notebook', title: 'Discovering design', text: 'Living in Tokyo sparked my interest in design, from the details of everyday life to the products people use.' },
      { name: 'Sakura', button: 'Visit the sakura', title: 'A moment under the sakura', text: 'The bird found a cherry blossom tree beneath Tokyo Tower.' }
    ]
  },
  maryland: {
    name: 'Maryland', location: 'MARYLAND · USA', intro: 'A new chapter studying human-computer interaction.',
    objects: [
      { name: 'HCIStudy', button: 'Visit the study desk', title: 'Studying HCI', text: "I moved to the US and earned a master's in human-computer interaction at the University of Maryland." },
      { name: 'UMDFlowers', button: 'Visit the flowers', title: 'Campus flowers', text: 'The bird found flowers on the Maryland campus.' }
    ]
  },
  lincoln: {
    name: 'Lincoln', location: 'NEBRASKA · USA', intro: 'My first role as a UX designer.',
    objects: [
      { name: 'Marketplace', button: 'Explore the marketplace', title: 'Designing at Spreetail', text: 'My first UX designer role was at Spreetail in Lincoln, Nebraska. I worked on internal e-commerce marketplace tools and helped scale a design system.', link: '../case-studies.html#listing', linkText: 'Explore Listing Doctor ↗' },
      { name: 'Sunflower', button: 'Visit the sunflowers', title: 'A Nebraska sunflower', text: 'The bird found sunflowers near the capitol.' }
    ]
  },
  vancouver: {
    name: 'Vancouver', location: 'BRITISH COLUMBIA · CANADA', intro: 'From edtech to enterprise AI and games.',
    objects: [
      { name: 'CCILearning', button: 'Visit CCI Learning', title: 'CCI Learning', text: 'At CCI Learning in Langley, I designed edtech products and worked on a design system.' },
      { name: 'EYInnovation', button: 'Visit EY', title: 'EY innovation', text: "At EY's innovation incubator, I worked on enterprise data and AI products, including EYQ.", link: '../case-studies.html#eyq', linkText: 'Explore EYQ ↗' },
      { name: 'EAGaming', button: 'Visit EA', title: 'Electronic Arts', text: 'At EA, I design data and analytics experiences for game teams.', link: '../case-studies.html#datacafe', linkText: 'Explore Data Cafe ↗' }
    ]
  }
};

export function startGame(model, placeId) {
  const place = places[placeId];
  const viewport = document.querySelector('#viewport');
  const loading = document.querySelector('#loading');
  const message = document.querySelector('#message');
  const reducedMotion = window.matchMedia('(prefers-reduced-motion: reduce)');
  document.title = `Explore ${place.name} in 3D | Vijit Bhati`;
  document.querySelector('#place-name').textContent = place.name;
  document.querySelector('#place-intro').textContent = place.intro;
  document.querySelector('.world-tag').textContent = place.location;
  document.querySelector('#story-title').textContent = `Hello, ${place.name}!`;
  message.textContent = 'Take the bird to an object to discover a story.';
  viewport.setAttribute('aria-label', `3D ${place.name} scene`);
  document.querySelector('.world').setAttribute('aria-label', `${place.name} 3D scene`);
  document.querySelector(`[data-place="${placeId}"]`).setAttribute('aria-current', 'page');
  const destinationButtons = document.querySelector('.destinations');
  place.objects.forEach((item) => {
    const button = document.createElement('button');
    button.type = 'button';
    button.dataset.object = item.name;
    button.textContent = item.button;
    const icon = document.createElementNS('http://www.w3.org/2000/svg', 'svg');
    icon.setAttribute('viewBox', '0 0 24 24');
    icon.setAttribute('fill', 'none');
    icon.setAttribute('stroke', 'currentColor');
    icon.setAttribute('stroke-width', '2');
    icon.setAttribute('stroke-linecap', 'round');
    icon.setAttribute('stroke-linejoin', 'round');
    icon.setAttribute('aria-hidden', 'true');
    const path = document.createElementNS('http://www.w3.org/2000/svg', 'path');
    path.setAttribute('d', 'M5 12h14M12 5l7 7-7 7');
    icon.append(path);
    button.append(icon);
    button.disabled = true;
    destinationButtons.append(button);
  });
  const buttons = document.querySelectorAll('.touch-controls button, .destinations button');
  buttons.forEach((button) => { button.disabled = true; });

  async function start() {
  const renderer = new THREE.WebGLRenderer({ antialias: true, alpha: false });
  renderer.setPixelRatio(Math.min(window.devicePixelRatio, 1.5));
  renderer.outputColorSpace = THREE.SRGBColorSpace;
  renderer.setClearColor(0xa7d2df);
  renderer.shadowMap.enabled = true;
  renderer.shadowMap.type = THREE.PCFSoftShadowMap;
  viewport.prepend(renderer.domElement);

  const look = atmospheres[placeId];
  const scene = new THREE.Scene();
  scene.background = createSky(look);
  scene.add(new THREE.HemisphereLight(look.hemi[0], look.hemi[1], look.hemi[2]));
  const sun = new THREE.DirectionalLight(look.sun[0], look.sun[1]);
  sun.position.set(...look.sunPos);
  sun.castShadow = true;
  sun.shadow.mapSize.set(1024, 1024);
  sun.shadow.camera.left = -12;
  sun.shadow.camera.right = 12;
  sun.shadow.camera.top = 12;
  sun.shadow.camera.bottom = -12;
  sun.shadow.camera.near = 0.1;
  sun.shadow.camera.far = 35;
  sun.shadow.normalBias = 0.03;
  scene.add(sun);
  const fill = new THREE.DirectionalLight(look.fill, 0.5);
  fill.position.set(6, 5, -6);
  scene.add(fill);
  const camera = new THREE.PerspectiveCamera(38, 1, 0.1, 200);
  camera.position.set(12, 11 + look.target, 17);
  const controls = new OrbitControls(camera, renderer.domElement);
  controls.target.set(0, look.target, 0);
  controls.enablePan = false;
  controls.minDistance = 11;
  controls.maxDistance = 30;
  controls.maxPolarAngle = Math.PI / 2.1;
  controls.minPolarAngle = 0.35;
  controls.update();

  const loader = new GLTFLoader().setMeshoptDecoder(MeshoptDecoder);
  const gltf = await loader.loadAsync(model);
  scene.add(gltf.scene);
  gltf.scene.updateMatrixWorld(true);
  const waterTextures = applyTextures(gltf.scene, renderer);
  const particles = createParticles(look.particles);
  if (particles) scene.add(particles);
  gltf.scene.traverse((object) => {
    if (object.isMesh) {
      object.castShadow = true;
      object.receiveShadow = true;
    }
  });
  const bird = gltf.scene.getObjectByName('LiverBird');
  const leftWing = gltf.scene.getObjectByName('WingLeft');
  const rightWing = gltf.scene.getObjectByName('WingRight');
  if (!bird || !leftWing || !rightWing) {
    throw new Error('The Blender scene is missing a required object.');
  }
  const targets = place.objects.map((item) => {
    const object = gltf.scene.getObjectByName(item.name);
    if (!object) throw new Error(`The Blender scene is missing ${item.name}.`);
    return { ...item, object };
  });
  const visited = new Set();
  const markers = targets.map((target, index) => {
    const box = new THREE.Box3().setFromObject(target.object);
    const marker = new THREE.Mesh(
      new THREE.OctahedronGeometry(1),
      new THREE.MeshStandardMaterial({ color: 0xff2a85, emissive: 0xff2a85, emissiveIntensity: 0.9, roughness: 0.35 })
    );
    marker.scale.set(0.14, 0.24, 0.14);
    marker.userData.baseY = box.max.y + 0.4 - target.object.position.y;
    marker.position.y = marker.userData.baseY;
    marker.userData.phase = index * 1.3;
    target.object.add(marker);
    return marker;
  });
  const progress = document.querySelector('#progress');
  const nextStop = document.querySelector('#next-stop');
  const updateProgress = () => {
    progress.textContent = `Discovered ${visited.size} of ${targets.length}`;
    if (visited.size === targets.length) {
      const next = order[order.indexOf(placeId) + 1];
      nextStop.href = next ? `?place=${next}` : 'index.html';
      nextStop.textContent = next ? `Next stop: ${places[next].name} →` : 'Back to the map →';
      nextStop.hidden = false;
    }
  };
  updateProgress();
  let destination = null;
  let arrival = null;
  let celebrationUntil = 0;
  let pointerStart = null;
  const raycaster = new THREE.Raycaster();
  const ground = new THREE.Plane(new THREE.Vector3(0, 1, 0), 0);
  const clock = new THREE.Clock();

  const resize = () => {
    const { width, height } = viewport.getBoundingClientRect();
    camera.aspect = width / height;
    camera.fov = THREE.MathUtils.radToDeg(2 * Math.atan(Math.tan(THREE.MathUtils.degToRad(38) / 2) * Math.max(1, 1.25 / camera.aspect)));
    camera.updateProjectionMatrix();
    renderer.setSize(width, height, false);
  };
  new ResizeObserver(resize).observe(viewport);
  resize();

  const showObject = (target) => {
    visited.add(target.name);
    const index = targets.indexOf(target);
    markers[index].material.color.set(0x2ecc8a);
    markers[index].material.emissive.set(0x2ecc8a);
    document.querySelector(`[data-object="${target.name}"]`).dataset.done = 'true';
    updateProgress();
    document.querySelector('#story-title').textContent = target.title;
    message.textContent = target.text;
    const storyLink = document.querySelector('#story-link');
    storyLink.hidden = !target.link;
    if (target.link) {
      storyLink.href = target.link;
      storyLink.textContent = target.linkText;
    }
    celebrationUntil = clock.elapsedTime + 1.2;
  };
  const walk = (x, z, callback = null) => {
    const point = new THREE.Vector3(THREE.MathUtils.clamp(x, -6.2, 6.2), 0, THREE.MathUtils.clamp(z, -1.0, 4.7));
    arrival = callback;
    if (reducedMotion.matches) {
      bird.position.copy(point);
      destination = null;
      if (arrival) arrival();
      arrival = null;
    } else {
      destination = point;
    }
  };
  const visit = (target) => {
    walk(target.object.position.x, target.object.position.z + 0.75, () => showObject(target));
  };
  const exploreNearby = () => {
    const target = targets.find((item) => {
      const dx = item.object.position.x - bird.position.x;
      const dz = item.object.position.z - bird.position.z;
      return Math.hypot(dx, dz) < 1.6;
    });
    if (target) showObject(target);
    else {
      document.querySelector('#story-title').textContent = 'Keep exploring';
      message.textContent = 'Walk closer to an object, or use the buttons below.';
      document.querySelector('#story-link').hidden = true;
    }
  };

  viewport.addEventListener('keydown', (event) => {
    if (event.target !== viewport) return;
    const moves = { ArrowLeft: [-0.8, 0], a: [-0.8, 0], ArrowRight: [0.8, 0], d: [0.8, 0], ArrowUp: [0, -0.8], w: [0, -0.8], ArrowDown: [0, 0.8], s: [0, 0.8] };
    const move = moves[event.key.toLowerCase()] || moves[event.key];
    if (move) {
      event.preventDefault();
      const origin = destination || bird.position;
      walk(origin.x + move[0], origin.z + move[1]);
    } else if (event.key.toLowerCase() === 'e' || event.key === 'Enter') {
      event.preventDefault();
      exploreNearby();
    }
  });
  renderer.domElement.addEventListener('pointerdown', (event) => { pointerStart = { x: event.clientX, y: event.clientY }; });
  renderer.domElement.addEventListener('pointerup', (event) => {
    if (!pointerStart || Math.hypot(event.clientX - pointerStart.x, event.clientY - pointerStart.y) > 6) return;
    const rect = renderer.domElement.getBoundingClientRect();
    const mouse = new THREE.Vector2((event.clientX - rect.left) / rect.width * 2 - 1, -(event.clientY - rect.top) / rect.height * 2 + 1);
    raycaster.setFromCamera(mouse, camera);
    const hits = raycaster.intersectObjects(targets.map((target) => target.object), true);
    if (hits.length) {
      const target = targets.find((item) => {
        let current = hits[0].object;
        while (current && current !== item.object) current = current.parent;
        return current === item.object;
      });
      if (target) visit(target);
    } else {
      const point = raycaster.ray.intersectPlane(ground, new THREE.Vector3());
      if (point) walk(point.x, point.z);
    }
    pointerStart = null;
  });
  document.querySelectorAll('[data-object]').forEach((button) => {
    button.addEventListener('click', () => {
      const target = targets.find((item) => item.object.name === button.dataset.object);
      if (target) visit(target);
    });
  });
  document.querySelectorAll('[data-move]').forEach((button) => {
    const moves = { up: [0, -1], down: [0, 1], left: [-1, 0], right: [1, 0] };
    button.addEventListener('click', () => {
      const origin = destination || bird.position;
      const move = moves[button.dataset.move];
      walk(origin.x + move[0], origin.z + move[1]);
    });
  });
  document.querySelector('#interact').addEventListener('click', exploreNearby);
  buttons.forEach((button) => { button.disabled = false; });
  loading.hidden = true;

  renderer.setAnimationLoop(() => {
    const delta = Math.min(clock.getDelta(), 0.05);
    const moving = destination !== null;
    if (moving) {
      const direction = destination.clone().sub(bird.position);
      direction.y = 0;
      const distance = direction.length();
      if (distance <= 2.5 * delta) {
        bird.position.copy(destination);
        destination = null;
        if (arrival) arrival();
        arrival = null;
      } else {
        bird.position.addScaledVector(direction.normalize(), 2.5 * delta);
        bird.rotation.y = Math.atan2(direction.x, direction.z);
      }
    }
    const celebrating = clock.elapsedTime < celebrationUntil;
    if (!reducedMotion.matches) {
      markers.forEach((marker) => {
        marker.position.y = marker.userData.baseY + Math.sin(clock.elapsedTime * 2 + marker.userData.phase) * 0.08;
        marker.rotation.y += delta * 1.2;
      });
      waterTextures.forEach((texture) => {
        texture.offset.x += delta * 0.02;
        texture.offset.y += delta * 0.01;
      });
      if (particles) particles.userData.update(delta, clock.elapsedTime);
    }
    if (!reducedMotion.matches) {
      bird.position.y = moving || celebrating ? Math.abs(Math.sin(clock.elapsedTime * 10)) * 0.1 : 0;
      leftWing.rotation.z = moving || celebrating ? Math.sin(clock.elapsedTime * 10) * 0.24 : 0;
      rightWing.rotation.z = -leftWing.rotation.z;
    }
    renderer.render(scene, camera);
  });
}

  start().catch((error) => {
    console.error('Unable to start the 3D scene:', error);
    loading.textContent = 'The 3D scene could not load. Your browser may not support WebGL. Choose another place using the map link above.';
  });
}
