import { startGlobe } from '../globe.js';

startGlobe().catch((error) => {
  console.error('Unable to start the globe:', error);
  const status = document.querySelector('#globe-status');
  status.textContent = 'The globe could not load in this browser. Choose a stop below to keep exploring.';
  status.hidden = false;
});
