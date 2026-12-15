const places = ['thapar', 'tokyo', 'maryland', 'lincoln', 'vancouver'];
const requested = new URLSearchParams(location.search).get('place');
const load = (name, onError) => {
  const script = document.createElement('script');
  script.src = `bundles/${name}.js`;
  script.onerror = onError;
  document.head.append(script);
};
if (places.includes(requested)) {
  document.querySelector('#map-view').hidden = true;
  document.querySelector('#scene-view').hidden = false;
  load(requested, () => {
    document.querySelector('#loading').textContent = 'The 3D scene could not load. Choose another place using the map link above.';
  });
} else {
  if (requested !== null) {
    const status = document.querySelector('#map-status');
    status.textContent = 'That destination is not available. Choose a place on the map.';
    status.hidden = false;
  }
  load('globe', () => {
    const status = document.querySelector('#globe-status');
    status.textContent = 'The globe could not load. Choose a stop below to keep exploring.';
    status.hidden = false;
  });
}
