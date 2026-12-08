(function () {
  if (document.querySelector('#map-view').hidden) return;

  const paths = Array.from(document.querySelectorAll('#route-progress path'));
  const bird = document.querySelector('#route-bird');
  const toggle = document.querySelector('#route-toggle');
  const reducedMotion = window.matchMedia('(prefers-reduced-motion: reduce)');
  const lengths = paths.map((path) => path.getTotalLength());
  const legDuration = 2600;
  const pauseAtStop = 900;
  const cycleDuration = paths.length * (legDuration + pauseAtStop) + 2000;
  let elapsed = 0;
  let lastTime = null;
  let frame = null;
  let playing = true;

  function draw() {
    let point = paths[0].getPointAtLength(0);
    paths.forEach((path, index) => {
      const progress = Math.max(0, Math.min((elapsed - index * (legDuration + pauseAtStop)) / legDuration, 1));
      const distance = lengths[index] * progress;
      path.style.strokeDasharray = `${lengths[index]}`;
      path.style.strokeDashoffset = `${lengths[index] - distance}`;
      if (elapsed >= index * (legDuration + pauseAtStop)) point = path.getPointAtLength(distance);
    });
    bird.setAttribute('transform', `translate(${point.x} ${point.y})`);
  }

  function tick(time) {
    if (lastTime !== null) elapsed += time - lastTime;
    lastTime = time;
    if (elapsed >= cycleDuration) elapsed = 0;
    draw();
    frame = requestAnimationFrame(tick);
  }

  function sync() {
    if (frame !== null) cancelAnimationFrame(frame);
    frame = null;
    lastTime = null;
    toggle.hidden = reducedMotion.matches;
    if (reducedMotion.matches) {
      paths.forEach((path) => {
        path.style.removeProperty('stroke-dasharray');
        path.style.removeProperty('stroke-dashoffset');
      });
      bird.setAttribute('visibility', 'hidden');
      return;
    }
    toggle.textContent = playing ? 'Pause animation' : 'Play animation';
    bird.setAttribute('visibility', 'visible');
    draw();
    if (playing && !document.hidden) frame = requestAnimationFrame(tick);
  }

  toggle.addEventListener('click', () => {
    playing = !playing;
    sync();
  });
  reducedMotion.addEventListener('change', sync);
  document.addEventListener('visibilitychange', sync);
  sync();
})();
