const places = ['thapar', 'tokyo', 'maryland', 'lincoln', 'vancouver'];
const requested = new URLSearchParams(location.search).get('place');
const place = places.includes(requested) ? requested : 'thapar';
const script = document.createElement('script');
script.src = `bundles/${place}.js`;
script.onerror = () => {
  document.querySelector('#loading').textContent = 'The 3D scene could not load. Return to the illustrated journey using the link above.';
};
document.head.append(script);
