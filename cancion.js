'use strict';

const grabacion = document.querySelector('#grabacion');
const velocidad = document.querySelector('#velocidad');

if (grabacion && velocidad) {
  velocidad.addEventListener('change', () => {
    grabacion.playbackRate = Number(velocidad.value);
  });
}
