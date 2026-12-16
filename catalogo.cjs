// Cada ejercicio dura cuatro pulsos. Las alturas usan notación científica.
// Los ejercicios son ejemplos didácticos para practicar por separado.
const ejercicios = {
  the_way_i_loved_you: [
    ['Guitarra acústica', 'En la estrofa usa un arpegio suave. En el estribillo abre el rasgueo y sube la intensidad sin acelerar.', 'D4 F#4 A4 F#4 D4 F#4 A4 F#4'],
    ['Batería', 'Ensaya el contraste entre estrofa y estribillo. Empieza con hi-hat cerrado y abre el sonido en los cambios de sección.', 'b h c h b h c h'],
  ],
  fairytale: [
    ['Violín', 'Empieza con arcos cortos separados. Luego agrupa las corcheas de dos en dos con una sola arcada y escucha si conservas el acento inicial.', 'D4 F4 A4 D5 C5 A4 F4 D4'],
    ['Piano', 'Practica un acompañamiento con la fundamental grave y el acorde desglosado en la mano derecha. Deja espacio para el violín.', 'D3:4 D4 F4 A4 F4'],
  ],
  paris: [
    ['Guitarra', 'Pulsa una cuerda por vez en la introducción. En la sección cantada mantén la mano derecha suave para dejar oír la voz.', 'E3 B3 E4 G4 B3 E4 G4 E4'],
    ['Bajo', 'Localiza el inicio de cada cambio de acorde. Practica primero una nota sostenida por cada dos tiempos.', 'E2:4 G2:4'],
  ],
  circulo_de_amor: [
    ['Percusión', 'Alterna golpe grave y agudo. Cuenta en voz alta y coloca los golpes agudos entre los tiempos fuertes.', 'b h b h c h b h'],
    ['Bajo', 'Trabaja la fundamental y la quinta con notas cortas. Mantén el ataque estable junto al golpe grave de la percusión.', 'A2 E3 A2 E3 G2 E3 A2 R'],
  ],
  te_quiero: [
    ['Guitarra', 'Deja sonar cada cuerda en el arpegio. Cambia de posición cuando termine la última nota del grupo.', 'G3 B3 D4 G4 B3 D4 G4 D4'],
    ['Bajo', 'Sostén las notas largas mientras la guitarra se mueve. Practica cerrar cada nota justo antes del siguiente ataque.', 'G2:4 D3:4'],
  ],
  chachachá: [
    ['Ukelele', 'Practica el punteo con pulgar e índice. Pasa de la cuerda de do a la de mi y luego a la de la sin tapar la nota anterior.', 'C4 E4 A4 E4 C4 E4 G4 A4'],
    ['Percusión', 'Marca las corcheas suavemente y cambia de timbre en los contratiempos. Acompaña a la voz con poco volumen.', 'h c h c h c b c'],
  ],
  eres: [
    ['Guitarra eléctrica', 'Usa sonido limpio y deja que el arpegio se sostenga. Comprueba que cada cuerda se oiga por separado antes de aumentar la velocidad.', 'D3 A3 D4 F#4 A4 F#4 D4 A3'],
    ['Bajo', 'Escucha cómo el grave sostiene las frases. Practica una nota por pulso y reduce la fuerza del ataque para equilibrarla con la guitarra.', 'D2:2 A2:2 B2:2 A2:2'],
  ],
  angel: [
    ['Guitarra', 'Desglosa el acorde con pulgar en el grave e índice y medio en los agudos. Deja sonar el final de cada grupo.', 'C3 G3 C4 E4 G4 E4 C4 G3'],
    ['Batería', 'Ensaya un pulso de balada. Toca el hi-hat ligero y mantén la caja en los tiempos dos y cuatro.', 'b h c h h h c h'],
  ],
  gossip: [
    ['Guitarra eléctrica', 'Ensaya el ataque del riff con púa alternada. Apaga las cuerdas entre grupos con la palma para que se distingan los silencios.', 'E3 E3 G3 R A3 G3 E3 R'],
    ['Batería', 'Mantén la caja firme y añade un golpe de bombo antes del cuarto tiempo. Empieza despacio para empatar con el riff.', 'b h c h b b c h'],
  ],
  coraline: [
    ['Guitarra', 'Empieza sin saturación. Mantén uniforme el arpegio de la parte tranquila y aumenta la intensidad sin modificar la duración de las notas.', 'A3 E4 A4 C5 E5 C5 A4 E4'],
    ['Bajo', 'Practica la entrada con notas largas. Escucha cuándo la voz deja un hueco y coloca ahí la transición al siguiente grave.', 'A2:4 F2:2 G2:2'],
  ],
  mia_sebastian: [
    ['Piano · mano derecha', 'Practica manos separadas. Sostén el grave de la izquierda y toca el dibujo de la derecha ligado. Ensaya sin pedal antes de añadirlo.', 'A3 C#4 E4 G#4 B4 G#4 E4 C#4'],
    ['Piano · mano izquierda', 'Sostén la primera nota y cambia de posición con la muñeca suelta. Mantén este registro más suave que la melodía.', 'A2:4 E3:4'],
  ],
  mark_chapman: [
    ['Guitarra eléctrica', 'Ensaya ataques cortos cerca del puente. Suelta la presión de la mano izquierda al final de cada motivo para cortar el sonido.', 'E3 E3 R G3 E3 A3 G3 R'],
    ['Batería', 'Cuenta las corcheas con el hi-hat y practica los golpes de bombo y caja antes de unir las tres partes.', 'b h c h b h c b'],
  ],
  i_want_you_back: [
    ['Bajo', 'Alterna índice y medio y ensaya las notas de paso lentamente. Mantén cortos los ataques para que se escuche la síncopa.', 'Ab2 C3 Db3 R Eb3 F3 Eb3 Db3'],
    ['Piano', 'Toca las respuestas cortas con la mano derecha. Escucha el bajo y corta cada ataque antes del siguiente golpe.', 'Ab4 R C5 Eb5 R C5 Bb4 R'],
  ],
  mammamia: [
    ['Bajo', 'Mantén un ataque parejo en las notas repetidas. Usa la mano izquierda para apagar el sonido en cada silencio.', 'E2 E2 E2 R G2 E2 A2 G2'],
    ['Guitarra eléctrica', 'Usa ataques apagados en el registro grave y deja sonar la nota más alta para marcar el cierre de la frase.', 'E3 R E3 G3 A3:2 G3 E3'],
  ],
  billie_jean: [
    ['Bajo', 'Practica esta vuelta del motivo de bajo en corcheas parejas. Alterna los dedos y evita acortar la última nota antes de repetir.', 'F#2 C#3 E3 F#3 E3 C#3 B2 C#3'],
    ['Batería', 'Mantén bombo en uno y tres y caja en dos y cuatro. Agrega corcheas parejas de hi-hat; el pentagrama muestra los golpes principales.', 'b h c h b h c h'],
  ],
  honey_r_u_coming: [
    ['Guitarra eléctrica', 'Trabaja el riff por grupos de dos tiempos. Apaga las cuerdas vecinas para conservar un ataque claro con distorsión.', 'A3 A3 C4 R D4 C4 A3 G3'],
    ['Bajo', 'Empata los ataques con el bombo y prueba sostener la última nota mientras la guitarra termina su respuesta.', 'A2:2 A2 G2 C3:2 G2:2'],
  ],
  in_and_out_of_love: [
    ['Sintetizador', 'Elige un sonido de ataque suave para el fondo armónico. Practica el arpegio con un sonido más seco antes de añadir reverberación.', 'A3 C4 E4 C4 G3 B3 D4 B3'],
    ['Percusión electrónica', 'Programa bombo en cada pulso. Coloca el hi-hat entre golpes y añade la caja en dos y cuatro cuando el ciclo sea estable.', 'b h b+c h b h b+c h'],
  ],
  zombie_ver_style_nene: [
    ['Guitarra eléctrica', 'Practica el acompañamiento de acordes abiertos. Empieza con arpegio y pasa al rasgueo manteniendo el mismo pulso.', 'E3 B3 E4 G4 E4 B3 G3 B3'],
    ['Bajo', 'Ensaya una fundamental por pulso y luego sostenla sobre dos pulsos. Usa el reproductor para elegir cuál encaja con el tramo que practicas.', 'E2:2 C3:2 G2:2 D3:2'],
  ],
  tqm: [
    ['Requinto', 'Trabaja el punteo en pequeños grupos. Prueba púa abajo y arriba, con un acento al inicio de cada respuesta.', 'A4 C5 E5 D5 C5 B4 A4 R'],
    ['Bajo', 'Mantén el grave firme y practica ataques alternados con la quinta. Deja un hueco al final del compás para la respuesta del requinto.', 'A2:2 E3 A2 G2:2 E3 R'],
  ],
  senorita: [
    ['Guitarra acústica', 'Distingue el grave del arpegio y las notas agudas de respuesta. Toca las notas altas con menos fuerza para dejar espacio al dúo.', 'A3 E4 G4 C5 A4 G4 E4 C4'],
    ['Percusión', 'Mantén el patrón ligero. Cuenta los contratiempos y usa el golpe agudo como referencia mientras alternan las dos voces.', 'b h R c b h c h'],
  ],
  read_your_diary: [
    ['Guitarra eléctrica', 'Ensaya el riff con ataques secos. Deja respirar los silencios antes de tocar con la grabación.', 'E3 G3 E3 R B3 A3 G3 R'],
    ['Bajo', 'Repite la nota grave sin acelerar. Alterna dedos y acorta el último ataque para dejar espacio a la guitarra.', 'E2 E2 E2 G2 E2 E2 A2 R'],
  ],
  i_know_what_you_did_last_summer: [
    ['Guitarra acústica', 'Alterna el grave con el rasgueo agudo. Practica cortes breves para copiar la separación entre las frases del dúo.', 'A3 E4 A4 R C5 A4 E4 R'],
    ['Percusión', 'Practica la caja en los tiempos dos y cuatro. Eleva la intensidad del golpe en el estribillo sin cambiar el tempo.', 'b h c h b b c h'],
  ],
};

const fs = require('node:fs');
const path = require('node:path');
const directorio = __dirname;
const lista = fs.readFileSync(path.join(directorio, 'lista_de_canciones.html'), 'utf8');
const tarjetas = [...lista.matchAll(/<div class="cancion">([\s\S]*?)<img src="([^"]+)"[\s\S]*?<\/div>/g)];
const nombresAudio = {
  'chachachá': 'chachacha',
  mark_chapman: 'chapman',
  mia_sebastian: 'mia_sebastians_theme',
  zombie_ver_style_nene: 'zombie_nene',
};
const instrumentosPrincipales = { fairytale: 'violin' };
const notas = { A: 'la', B: 'si', C: 'do', D: 're', E: 'mi', F: 'fa', G: 'sol' };
const golpes = { b: 'bombo o grave', c: 'caja o golpe agudo', h: 'hi-hat o golpe ligero' };

function describir(evento) {
  const [altura, duracion = '1'] = evento.split(':');
  const figura = { 1: 'corchea', 2: 'negra', 4: 'blanca' }[duracion];
  if (altura === 'R') return 'silencio de ' + figura;
  if (/^[bch+]+$/.test(altura)) return altura.split('+').map(golpe => golpes[golpe]).join(' + ') + ' · ' + figura;
  const [, letra, accidental, octava] = altura.match(/^([A-G])([#b]?)([0-8])$/);
  return notas[letra] + ({ '#': '♯', b: '♭' }[accidental] || '') + octava + ' · ' + figura;
}

const referencias = {
  mia_sebastian: '<p><a href="https://faber-product-media.s3.amazonaws.com/b39249b6-7dd2-4e20-a2c1-c3869ef3df54">Vista previa de la partitura para piano (Faber Music)</a></p>',
};

function pagina(titulo, artista, portada, archivo, partes, id) {
  const instrumental = id === 'mia_sebastian';
  const archivoDatos = path.join(__dirname, archivo + '.js');
  const transcripcion = fs.existsSync(archivoDatos);
  const datos = transcripcion
    ? JSON.parse(fs.readFileSync(archivoDatos, 'utf8').replace(/^window\.transcripcionMusicLine\s*=\s*/, '').replace(/;?\s*$/, ''))
    : null;
  const instrucciones = {
    bass: 'Sigue el pulso de la grabación y practica las notas graves por tramos. Empieza despacio y escucha dónde cambia cada nota.',
    guitar: 'Practica las entradas y duraciones que aparecen en la partitura. Escucha la grabación para ajustar el ataque y los silencios.',
    ukulele: 'Practica las entradas y duraciones de la cuerda pulsada en la partitura. Escucha la grabación y conserva un pulso ligero.',
    violin: 'Es la melodía principal. Practica cada frase con arco ligado y cambia de cuerda suavemente; después sigue sus entradas con la grabación.',
    piano: 'Practica las notas por tramos y respeta sus duraciones. Si tocas con ambas manos, empieza con cada registro por separado.',
    drums: 'Usa la partitura como guía de los golpes detectados. Practica primero cada patrón lentamente y luego acompaña el pulso.',
    accordion: 'Practica la línea melódica y las notas sostenidas que aparecen en la partitura. Mantén el fuelle parejo al cambiar de frase.',
  };
  const pistasInstrumentales = (datos?.pistas || []).filter(pista => !['vocals', 'other'].includes(pista.id));
  const principal = instrumentosPrincipales[id];
  pistasInstrumentales.sort((a, b) => Number(b.id === principal) - Number(a.id === principal));
  const instrumentos = pistasInstrumentales.map(pista => `
        <article class="instrumento-detectado${pista.id === principal ? ' principal' : ''}">
          <h3>${pista.nombre}${pista.id === principal ? ' <span class="etiqueta-principal">Instrumento principal</span>' : ''}</h3>
          <p>${instrucciones[pista.id] || 'Escucha la grabación y estudia las notas detectadas en la partitura.'}</p>
          <button type="button" class="seleccionar-pista" data-pista="${pista.id}">Ver partitura de ${pista.nombre}</button>
        </article>`).join('');

  return `<!DOCTYPE html>
<html lang="es">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>${titulo} · Music Line</title>
  <link rel="stylesheet" href="fonts.css">
  <link rel="stylesheet" href="site-header.css">
  <link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Material+Symbols+Outlined:opsz,wght,FILL,GRAD@24,400,0,0&icon_names=library_music,piano,instant_mix,home">
  <link rel="stylesheet" href="cancion.css">
  ${transcripcion ? `<script defer src="${archivo}.js"></script>
  <script defer src="transcripcion.js"></script>` : ''}
  <script defer src="cancion.js"></script>
</head>
<body>
  <header class="site-header">
    <a class="site-brand" href="index.html">
      <img class="site-logo" src="music_line.png" alt="Music Line">
      <span>Music Line</span>
    </a>
    <nav class="site-nav" aria-label="Navegación principal">
      <a href="index.html">
        <span class="material-symbols-outlined">home</span>
        Inicio</a>
      <a href="lista_de_canciones.html" aria-current="page">
        <span class="material-symbols-outlined">library_music</span>
        Canciones</a>
      <a href="instrumentos.html">
        <span class="material-symbols-outlined">piano</span>
        Instrumentos</a>
      <a href="Metronomo.html">
        <span class="material-symbols-outlined">instant_mix</span>
        Metrónomo</a>
    </nav>
  </header>
  <main>
    <section class="grabacion" aria-labelledby="titulo">
      <img src="${portada}" alt="" width="176" height="176">
      <div>
        <p class="artista">${artista}</p>
        <h1 id="titulo">${titulo}</h1>
        <audio id="grabacion" controls preload="metadata" src="${archivo}.mp3">
          <a href="${archivo}.mp3">Abrir el audio</a>
        </audio>
        <div class="controles">
          <label for="velocidad">Velocidad</label>
          <select id="velocidad">
            <option value="0.5">0.5×</option>
            <option value="0.75">0.75×</option>
            <option value="1" selected>1×</option>
          </select>
        </div>
      </div>
    </section>
    ${transcripcion ? `<section class="seguimiento" aria-labelledby="partitura">
      <h2 id="partitura">Partituras y letra de la grabación</h2>
      <p>Elige un instrumento en “Cómo tocarla” o usa el selector. Reproduce el MP3 para seguir sus notas. Puedes pulsar un punto del pentagrama o una palabra de la letra para ir a ese momento.</p>
      <p class="notas">La separación de instrumentos, las notas y los tiempos de la letra se estiman a partir del audio.</p>
      <div class="controles">
        <label for="pista">Instrumento</label>
        <select id="pista"></select>
      </div>
      <div class="controles">
        <button type="button" id="tramo-anterior">← Tramo anterior</button>
        <output id="tramo"></output>
        <button type="button" id="tramo-siguiente">Tramo siguiente →</button>
      </div>
      <canvas id="partitura-grabacion" class="pentagrama" width="960" height="184" aria-label="Pentagrama de la pista seleccionada"></canvas>
      <h3>${instrumental ? 'Tema instrumental' : 'Letra sincronizada'}</h3>
      ${instrumental ? '<p>La pieza se interpreta al piano.</p>' : '<ol id="letra-grabacion" aria-label="Palabras de la canción"></ol>'}
    </section>` : ''}
    <section aria-labelledby="practica">
      <h2 id="practica">Cómo tocarla</h2>
      <p class="intro">Estos son los instrumentos con pistas identificables en esta grabación. Elige uno para abrir su partitura y seguir sus notas con el audio.</p>
      <div class="instrumentos">${instrumentos || '<p>No se detectaron pistas instrumentales identificables.</p>'}
      </div>
      ${referencias[id] || ''}
    </section>
  </main>
</body>
</html>
`;
}

if (tarjetas.length !== Object.keys(ejercicios).length) throw new Error('La lista y el catálogo tienen distinto tamaño.');
for (const [, tarjeta, portada] of tarjetas) {
  const titulo = tarjeta.match(/<h2>(.*?)<\/h2>/)[1].replace(/&(?=\s)/g, '&amp;');
  const artista = tarjeta.match(/<p>(.*?)<\/p>/)[1];
  const enlace = decodeURIComponent(tarjeta.match(/href="([^"]+\.html)"/)[1]);
  const id = enlace.slice(0, -5);
  const archivo = nombresAudio[id] || id;
  if (!ejercicios[id] || !fs.existsSync(path.join(directorio, archivo + '.mp3'))) {
    throw new Error('Falta el ejercicio o el audio para ' + id);
  }
  fs.writeFileSync(path.join(directorio, enlace), pagina(titulo, artista, portada, archivo, ejercicios[id], id));
}
