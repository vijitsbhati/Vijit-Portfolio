(() => {
  const scene = document.getElementById('scene-world');
  const controls = document.querySelector('.scene-controls');
  if (scene && controls) {
    controls.hidden = false;
    let angle = 0;
    controls.addEventListener('click', (event) => {
      const button = event.target.closest('button');
      if (!button) return;

      if (button.hasAttribute('data-reset')) {
        angle = 0;
      } else {
        angle = Math.max(-40, Math.min(40, angle + Number(button.dataset.rotate)));
      }
      scene.style.setProperty('--turn', `${angle}deg`);
    });
  }

  const map = document.querySelector('.journey-map');
  const world = document.querySelector('.map-world');
  const back = document.querySelector('.map-return');
  const start = document.querySelector('.journey-start');
  const adventure = document.querySelector('.adventure');
  const fullStoryLabel = document.querySelector('.full-story-label');
  const gameScene = document.querySelector('.adventure-scene');
  const bird = document.querySelector('.bird');
  const hotspots = document.querySelector('.scene-hotspots');
  const decor = document.querySelector('.scene-decor');
  const title = document.querySelector('#adventure-title');
  const kicker = document.querySelector('.adventure-kicker');
  const progress = document.querySelector('.adventure-progress');
  const scenePlace = document.querySelector('.scene-place');
  const momentLabel = document.querySelector('.moment-label');
  const momentTitle = document.querySelector('.moment-title');
  const momentText = document.querySelector('.moment-text');
  const steps = document.querySelector('.adventure-steps');
  const previous = document.querySelector('.adventure-previous');
  const next = document.querySelector('.adventure-next');
  const moveLeft = document.querySelector('.move-left');
  const moveRight = document.querySelector('.move-right');
  const interactNearby = document.querySelector('.interact-nearby');
  if (!map || !world || !back || !start || !adventure || !fullStoryLabel || !gameScene || !bird || !hotspots || !decor || !title || !kicker || !progress || !scenePlace || !momentLabel || !momentTitle || !momentText || !steps || !previous || !next || !moveLeft || !moveRight || !interactNearby) {
    console.error('Journey game could not start: a required element is missing.');
    return;
  }

  const text = (selector) => document.querySelector(selector)?.textContent.trim();
  const places = [
    { id: 'thapar', name: 'Thapar', location: 'PATIALA, INDIA', objects: [
      { title: 'Learning to build', label: 'Campus notes', icon: '📚', x: 34, y: 76, text: text('.university .panel-copy > p:not(.panel-index)') },
      { title: 'A little campus garden', label: 'Flowers', icon: '🌼', x: 76, y: 85, reaction: 'The flowers bloom as the bird wanders by.', effect: '✿  ✼  ✿  ✼  ✿' }
    ] },
    { id: 'tokyo', name: 'Tokyo', location: 'TOKYO, JAPAN', objects: [
      { title: 'A first job in tech', label: 'Work desk', icon: '💻', x: 23, y: 74, text: text('.tokyo-copy p:not(.panel-index)') },
      { title: 'Discovering design', label: 'Design notebook', icon: '✏️', x: 53, y: 54, text: text('.design-copy > p:not(.section-label)') },
      { title: 'Sakura in Tokyo', label: 'Sakura', icon: '🌸', x: 79, y: 83, reaction: 'A flurry of cherry blossoms follows the bird.', effect: '🌸  ✿  🌸  ✿  🌸' }
    ] },
    { id: 'maryland', name: 'Maryland', location: 'COLLEGE PARK, USA', objects: [
      { title: 'Studying human-computer interaction', label: 'HCI books', icon: '📖', x: 34, y: 75, text: text('.maryland-copy > p:not(.panel-index)') },
      { title: 'A campus in bloom', label: 'Flowers', icon: '🌷', x: 76, y: 84, reaction: 'The campus flowers open up.', effect: '✿  🌷  ✿  🌷  ✿' }
    ] },
    { id: 'lincoln', name: 'Lincoln', location: 'LINCOLN, USA', objects: [
      { title: 'My first UX role', label: 'Marketplace', icon: '📦', x: 34, y: 75, text: text('.lincoln-copy > p:not(.panel-index)') },
      { title: 'A little sunshine', label: 'Sunflower', icon: '🌻', x: 76, y: 84, reaction: 'The sunflower turns toward the light.', effect: '✦  🌻  ✦  🌻  ✦' }
    ] },
    { id: 'vancouver', name: 'Vancouver', location: 'BRITISH COLUMBIA, CANADA', objects: [
      { title: 'CCI Learning', label: 'Learning', icon: '📚', x: 21, y: 71, text: text('.vancouver-job:nth-child(1) p:not(.job-number)') },
      { title: 'EY', label: 'Innovation', icon: '💡', x: 50, y: 66, text: text('.vancouver-job:nth-child(2) p:not(.job-number)') },
      { title: 'Electronic Arts', label: 'Games', icon: '🎮', x: 79, y: 71, text: text('.vancouver-job:nth-child(3) p:not(.job-number)') },
      { title: 'A waterfront pause', label: 'Waterfront', icon: '⛵', x: 53, y: 92, reaction: 'The bird watches boats on the water.', effect: '≈  ⛵  ≈  ⛵  ≈' }
    ] }
  ];
  if (places.some((place) => !map.querySelector(`button[data-destination="${place.id}"]`) || place.objects.some((object) => !object.text && !object.reaction))) {
    console.error('Journey game could not start: a destination or story is missing.');
    return;
  }

  let selectedButton;
  let zooming = false;
  let placeIndex = 0;
  let position = { x: 15, y: 91 };
  let movementTimer;
  const discovered = places.map(() => new Set());
  const reducedMotion = () => window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  const cancelMovement = () => {
    window.clearTimeout(movementTimer);
    bird.classList.remove('is-walking');
  };
  const walkTo = (x, y, onArrival) => {
    cancelMovement();
    position = { x: Math.max(10, Math.min(90, x)), y: Math.max(62, Math.min(94, y)) };
    gameScene.style.setProperty('--bird-x', `${position.x}%`);
    gameScene.style.setProperty('--bird-y', `${position.y}%`);
    if (reducedMotion()) {
      if (onArrival) onArrival();
      return;
    }
    bird.classList.add('is-walking');
    movementTimer = window.setTimeout(() => {
      bird.classList.remove('is-walking');
      if (onArrival) onArrival();
    }, 550);
  };
  const updateDiscoveries = () => {
    const total = places[placeIndex].objects.filter((object) => object.text).length;
    steps.textContent = `MEMORIES FOUND: ${discovered[placeIndex].size} / ${total}`;
  };
  const activateObject = (index) => {
    const place = places[placeIndex];
    const object = place.objects[index];
    if (object.text) discovered[placeIndex].add(index);
    momentLabel.textContent = object.text ? 'A MEMORY FOUND' : 'A LITTLE MOMENT';
    momentTitle.textContent = object.title;
    momentText.textContent = object.text || object.reaction;
    hotspots.querySelectorAll('.scene-hotspot').forEach((button, buttonIndex) => {
      button.classList.toggle('is-active', buttonIndex === index);
      button.classList.toggle('is-discovered', discovered[placeIndex].has(buttonIndex));
    });
    updateDiscoveries();
    bird.classList.remove('is-interacting');
    decor.classList.remove('is-celebrating');
    decor.style.setProperty('--effect', `"${object.effect || '✦  ✦  ✦  ✦  ✦'}"`);
    if (!reducedMotion()) {
      void bird.offsetWidth;
      bird.classList.add('is-interacting');
      decor.classList.add('is-celebrating');
    }
  };
  const visitObject = (index) => {
    const object = places[placeIndex].objects[index];
    walkTo(object.x, object.y + 8, () => activateObject(index));
  };
  const renderPlace = () => {
    cancelMovement();
    const place = places[placeIndex];
    document.body.dataset.destination = place.id;
    selectedButton = map.querySelector(`button[data-destination="${place.id}"]`);
    gameScene.dataset.place = place.id;
    gameScene.setAttribute('aria-label', `Explore ${place.name}`);
    bird.classList.remove('is-interacting');
    decor.classList.remove('is-celebrating');
    position = { x: 15, y: 91 };
    gameScene.style.setProperty('--bird-x', `${position.x}%`);
    gameScene.style.setProperty('--bird-y', `${position.y}%`);
    title.textContent = place.name;
    kicker.textContent = place.location;
    progress.textContent = `STOP ${String(placeIndex + 1).padStart(2, '0')} / 05`;
    scenePlace.textContent = place.location;
    momentLabel.textContent = 'TIME TO EXPLORE';
    momentTitle.textContent = `Hello, ${place.name}!`;
    momentText.textContent = 'Select an object in the scene and the bird will go explore it.';
    hotspots.replaceChildren(...place.objects.map((object, index) => {
      const button = document.createElement('button');
      button.type = 'button';
      button.className = 'scene-hotspot';
      button.classList.toggle('is-discovered', discovered[placeIndex].has(index));
      button.style.setProperty('--x', `${object.x}%`);
      button.style.setProperty('--y', `${object.y}%`);
      button.setAttribute('aria-label', `Explore ${object.label}`);
      const icon = document.createElement('span');
      icon.className = 'scene-hotspot-icon';
      icon.setAttribute('aria-hidden', 'true');
      icon.textContent = object.icon;
      const label = document.createElement('span');
      label.className = 'scene-hotspot-label';
      label.textContent = object.label;
      button.append(icon, label);
      button.addEventListener('click', () => visitObject(index));
      return button;
    }));
    updateDiscoveries();
    previous.disabled = placeIndex === 0;
    next.textContent = placeIndex === places.length - 1 ? 'Back to map →' : `Next: ${places[placeIndex + 1].name} →`;
  };
  const returnToMap = () => {
    cancelMovement();
    delete document.body.dataset.destination;
    map.hidden = false;
    window.scrollTo({ top: 0, behavior: 'instant' });
    selectedButton.focus({ preventScroll: true });
  };
  const openPlace = (button) => {
    if (zooming) return;
    const index = places.findIndex((place) => place.id === button.dataset.destination);
    if (index < 0) return;
    placeIndex = index;
    selectedButton = button;
    zooming = true;
    const worldRect = world.getBoundingClientRect();
    const buttonRect = button.getBoundingClientRect();
    world.style.setProperty('--zoom-x', `${buttonRect.left + buttonRect.width / 2 - worldRect.left}px`);
    world.style.setProperty('--zoom-y', `${buttonRect.top + buttonRect.height / 2 - worldRect.top}px`);
    world.classList.add('is-zooming');
    const openStory = () => {
      renderPlace();
      map.hidden = true;
      world.classList.remove('is-zooming');
      title.focus({ preventScroll: true });
      window.scrollTo({ top: 0, behavior: 'instant' });
      zooming = false;
    };
    if (reducedMotion()) openStory();
    else window.setTimeout(openStory, 600);
  };
  map.addEventListener('click', (event) => {
    const button = event.target.closest('button[data-destination]');
    if (button) openPlace(button);
  });
  start.addEventListener('click', () => openPlace(map.querySelector('[data-destination="thapar"]')));
  gameScene.addEventListener('click', (event) => {
    if (event.target.closest('button')) return;
    const rect = gameScene.getBoundingClientRect();
    walkTo((event.clientX - rect.left) / rect.width * 100, (event.clientY - rect.top) / rect.height * 100);
  });
  const exploreNearby = () => {
    const objects = places[placeIndex].objects;
    let nearest = -1;
    let distance = Infinity;
    objects.forEach((object, index) => {
      const current = Math.hypot((position.x - object.x) / 18, (position.y - (object.y + 8)) / 14);
      if (current < distance) {
        nearest = index;
        distance = current;
      }
    });
    if (distance <= 1) visitObject(nearest);
    else {
      momentLabel.textContent = 'KEEP EXPLORING';
      momentTitle.textContent = 'Walk a little closer';
      momentText.textContent = 'Move the bird near an object, or select the object directly.';
    }
  };
  gameScene.addEventListener('keydown', (event) => {
    if (event.target !== gameScene) return;
    const moves = { ArrowLeft: [-7, 0], a: [-7, 0], ArrowRight: [7, 0], d: [7, 0], ArrowUp: [0, -5], w: [0, -5], ArrowDown: [0, 5], s: [0, 5] };
    const move = moves[event.key];
    if (move) {
      event.preventDefault();
      walkTo(position.x + move[0], position.y + move[1]);
    } else if (event.key.toLowerCase() === 'e' || event.key === 'Enter') {
      event.preventDefault();
      exploreNearby();
    }
  });
  moveLeft.addEventListener('click', () => walkTo(position.x - 12, position.y));
  moveRight.addEventListener('click', () => walkTo(position.x + 12, position.y));
  interactNearby.addEventListener('click', exploreNearby);
  next.addEventListener('click', () => {
    if (placeIndex < places.length - 1) {
      placeIndex++;
    } else {
      returnToMap();
      return;
    }
    renderPlace();
  });
  previous.addEventListener('click', () => {
    if (placeIndex > 0) {
      placeIndex--;
    }
    renderPlace();
    if (previous.disabled) next.focus({ preventScroll: true });
  });
  back.addEventListener('click', returnToMap);
  adventure.hidden = false;
  fullStoryLabel.hidden = false;
  back.hidden = false;
  map.hidden = false;
  document.body.classList.add('map-ready');
})();
