'use strict';

(() => {
  const datos = window.transcripcionMusicLine;
  if (!datos) return;
  const audio = document.querySelector('#grabacion');
  const selector = document.querySelector('#pista');
  const lienzo = document.querySelector('#partitura-grabacion');
  const ctx = lienzo.getContext('2d');
  const anterior = document.querySelector('#tramo-anterior');
  const siguiente = document.querySelector('#tramo-siguiente');
  const tramo = document.querySelector('#tramo');
  const letra = document.querySelector('#letra-grabacion');
  const pistas = datos.pistas.filter(parte => !['vocals', 'other'].includes(parte.id));
  const duracionTramo = 6;
  const xInicial = 88;
  const xFinal = 930;
  const escala = ['do', 'do♯', 're', 're♯', 'mi', 'fa', 'fa♯', 'sol', 'sol♯', 'la', 'la♯', 'si'];
  const grados = [0, 0, 1, 1, 2, 3, 3, 4, 4, 5, 5, 6];
  const percusion = { 36: ['bombo', 112], 38: ['caja', 92], 42: ['hi-hat', 72] };
  const palabras = [];
  let palabraActiva;
  let pista = pistas[0];
  let tiempoTramo = -1;
  let visibles = [];
  let yInferior = 112;
  let claveGrave = false;
  let cuadro;
  let ultimoDibujo = -Infinity;

  function grado(midi) {
    return (Math.floor(midi / 12) - 1) * 7 + grados[midi % 12];
  }

  function reloj(segundos) {
    return Math.floor(segundos / 60) + ':' + String(Math.floor(segundos % 60)).padStart(2, '0');
  }

  function irA(tiempo) {
    audio.currentTime = Math.max(0, Math.min(tiempo, datos.duracion - 0.015));
    actualizar();
  }

  for (const parte of pistas) selector.add(new Option(parte.nombre, parte.id));
  if (letra) {
    for (const linea of datos.letra) {
      const fila = document.createElement('li');
      for (const [inicio, fin, texto] of linea) {
        const boton = document.createElement('button');
        boton.type = 'button';
        boton.textContent = texto;
        boton.title = reloj(inicio);
        boton.addEventListener('click', () => irA(inicio));
        fila.append(boton);
        palabras.push({ inicio, fin, boton, fila });
      }
      letra.append(fila);
    }
    palabras.sort((a, b) => a.inicio - b.inicio);
    if (!palabras.length) {
      const fila = document.createElement('li');
      fila.textContent = datos.letraPendiente
        ? 'La letra original de esta canción está pendiente de revisión.'
        : 'La transcripción automática no encontró palabras claras.';
      letra.append(fila);
    }
  }

  function actualizarLetra(tiempo) {
    let izquierda = 0;
    let derecha = palabras.length;
    while (izquierda < derecha) {
      const mitad = (izquierda + derecha) >>> 1;
      if (palabras[mitad].inicio <= tiempo) izquierda = mitad + 1;
      else derecha = mitad;
    }
    const anterior = palabras[izquierda - 1];
    const activa = anterior && tiempo < anterior.fin ? anterior : undefined;
    if (activa === palabraActiva) return;
    palabraActiva?.boton.removeAttribute('aria-current');
    if (activa) {
      activa.boton.setAttribute('aria-current', 'true');
      if (activa.fila !== palabraActiva?.fila) {
        letra.scrollTop = Math.max(0, activa.fila.offsetTop - letra.clientHeight / 3);
      }
    }
    palabraActiva = activa;
  }

  function linea(x1, y1, x2, y2) {
    ctx.beginPath();
    ctx.moveTo(x1, y1);
    ctx.lineTo(x2, y2);
    ctx.stroke();
  }

  function posicion(segundos) {
    return xInicial + (segundos - tiempoTramo) * (xFinal - xInicial) / duracionTramo;
  }

  function dibujar(tiempo) {
    ctx.clearRect(0, 0, lienzo.width, lienzo.height);
    ctx.strokeStyle = '#b5a698';
    ctx.fillStyle = '#31241d';
    ctx.lineWidth = 1;
    for (let y = yInferior - 40; y <= yInferior; y += 10) linea(18, y, xFinal, y);
    const bateria = pista?.id === 'drums';
    ctx.font = '42px "Segoe UI Symbol", serif';
    ctx.fillText(bateria ? 'Ⅱ' : claveGrave ? '𝄢' : '𝄞', 25, yInferior - (claveGrave ? 13 : 4));
    ctx.font = '14px Questrial, sans-serif';
    const fin = Math.min(tiempoTramo + duracionTramo, datos.duracion);
    for (let segundo = tiempoTramo; segundo <= fin; segundo++) {
      const x = posicion(segundo);
      ctx.strokeStyle = '#eadfd4';
      linea(x, 15, x, lienzo.height - 28);
      ctx.fillStyle = '#604e42';
      ctx.fillText(reloj(segundo), x - 12, lienzo.height - 12);
    }
    const cursor = posicion(tiempo);
    ctx.strokeStyle = '#ae582a';
    linea(cursor, 15, cursor, lienzo.height - 28);

    for (const [inicio, duracion, midi] of visibles) {
      const x = posicion(Math.max(inicio, tiempoTramo));
      const y = bateria ? percusion[midi][1] : yInferior + ((claveGrave ? 18 : 30) - grado(midi)) * 5;
      const activo = inicio <= tiempo && tiempo < inicio + duracion;
      ctx.strokeStyle = ctx.fillStyle = activo ? '#ae582a' : '#31241d';
      ctx.lineWidth = 1.4;
      for (let extra = yInferior - 50; extra >= y; extra -= 10) linea(x - 8, extra, x + 8, extra);
      for (let extra = yInferior + 10; extra <= y; extra += 10) linea(x - 8, extra, x + 8, extra);
      if (!bateria && escala[midi % 12].includes('♯')) {
        ctx.font = '15px serif';
        ctx.fillText('♯', x - 13, y + 4);
      }
      if (bateria && midi === 42) {
        linea(x - 4, y - 4, x + 4, y + 4);
        linea(x + 4, y - 4, x - 4, y + 4);
      } else {
        ctx.beginPath();
        ctx.ellipse(x, y, 5.8, 3.8, -0.25, 0, Math.PI * 2);
        ctx.fill();
      }
      if (!bateria) {
        ctx.lineWidth = 2;
        linea(x + 4, y, posicion(Math.min(inicio + duracion, fin)), y);
      }
    }
  }

  function actualizar(cambioPista = false) {
    const tiempo = Math.min(audio.currentTime, datos.duracion - 0.001);
    const inicio = Math.floor(tiempo / duracionTramo) * duracionTramo;
    if (inicio !== tiempoTramo || cambioPista) {
      tiempoTramo = inicio;
      const fin = Math.min(inicio + duracionTramo, datos.duracion);
      visibles = (pista?.notas || []).filter(([t, d]) => t < fin && t + d > inicio);
      tramo.textContent = reloj(inicio) + ' – ' + reloj(fin);
      anterior.disabled = inicio === 0;
      siguiente.disabled = fin >= datos.duracion;
    }
    dibujar(tiempo);
    actualizarLetra(tiempo);
  }

  function cambiarPista() {
    pista = pistas.find(parte => parte.id === selector.value);
    claveGrave = pista?.id === 'bass';
    yInferior = 112;
    let altura = 184;
    if (pista && pista.id !== 'drums') {
      const base = claveGrave ? 18 : 30;
      const posiciones = pista.notas.map(([, , midi]) => (base - grado(midi)) * 5);
      yInferior = Math.max(112, 22 - Math.min(...posiciones));
      altura = Math.max(184, yInferior + Math.max(...posiciones) + 32);
    }
    lienzo.height = altura;
    actualizar(true);
  }

  for (const boton of document.querySelectorAll('.seleccionar-pista')) {
    boton.addEventListener('click', () => {
      selector.value = boton.dataset.pista;
      cambiarPista();
      document.querySelector('#partitura-grabacion').scrollIntoView({ behavior: 'smooth', block: 'center' });
    });
  }

  selector.addEventListener('change', cambiarPista);
  anterior.addEventListener('click', () => irA(tiempoTramo - duracionTramo));
  siguiente.addEventListener('click', () => irA(tiempoTramo + duracionTramo));
  lienzo.addEventListener('click', evento => {
    const rect = lienzo.getBoundingClientRect();
    const x = (evento.clientX - rect.left) * lienzo.width / rect.width;
    if (x >= xInicial && x <= xFinal) irA(tiempoTramo + (x - xInicial) * duracionTramo / (xFinal - xInicial));
  });
  function animar(milisegundos) {
    if (milisegundos - ultimoDibujo >= 30) {
      actualizar();
      ultimoDibujo = milisegundos;
    }
    cuadro = requestAnimationFrame(animar);
  }

  function detener() {
    cancelAnimationFrame(cuadro);
    actualizar();
  }

  audio.addEventListener('play', () => {
    cancelAnimationFrame(cuadro);
    cuadro = requestAnimationFrame(animar);
  });
  audio.addEventListener('pause', detener);
  audio.addEventListener('ended', detener);
  audio.addEventListener('timeupdate', () => {
    if (audio.paused) actualizar();
  });
  audio.addEventListener('seeked', () => actualizar());
  document.fonts.ready.then(() => actualizar());
  cambiarPista();
})();
