const places = ['thapar', 'tokyo', 'maryland', 'lincoln', 'vancouver'];
const requested = new URLSearchParams(location.search).get('place');
if (places.includes(requested)) {
  document.querySelector('#map-view').hidden = true;
  document.querySelector('#scene-view').hidden = false;
  const script = document.createElement('script');
  script.src = `bundles/${requested}.js`;
  script.onerror = () => {
    document.querySelector('#loading').textContent = 'The 3D scene could not load. Choose another place using the map link above.';
  };
  document.head.append(script);
} else if (requested !== null) {
  const status = document.querySelector('#map-status');
  status.textContent = 'That destination is not available. Choose a place on the map.';
  status.hidden = false;
}
