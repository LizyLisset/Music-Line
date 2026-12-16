"""Alinea la letra original palabra por palabra con la voz aislada del MP3."""

import json
import re
import sys
import unicodedata
from pathlib import Path

import torch
import torchaudio

GUIAS = Path(__file__).resolve().parent
TRANSCRIPCIONES = GUIAS
ORIGINALES = GUIAS / "letras-originales.json"
CACHE = Path(sys.argv[1]).resolve()
IDS = sys.argv[2:]
if not IDS:
    raise SystemExit("Uso: alinear_forzado.py CACHE ID_CANCION [ID_CANCION ...]")

torch.set_num_threads(4)
bundle = torchaudio.pipelines.MMS_FA
print("Cargando alineador multilingüe…", flush=True)
modelo = bundle.get_model(with_star=False).eval()
tokenizar = bundle.get_tokenizer()
alineador = bundle.get_aligner()
originales = json.loads(ORIGINALES.read_text(encoding="utf-8"))
numeros = {"2": "two", "5": "five", "1916": "nineteen sixteen"}


def unidades(entrada):
    normal = unicodedata.normalize("NFKD", entrada.lower())
    normal = "".join(c for c in normal if not unicodedata.combining(c))
    if normal in numeros:
        return numeros[normal].split()
    if entrada.upper() == entrada and len(entrada) in (2, 3, 4) and entrada.isalpha():
        return list(entrada.lower())
    salida = []
    for segmento in normal.split("-"):
        letras = re.findall(r"[a-z']+", segmento)
        salida.extend(parte.strip("'") for parte in letras if parte.strip("'"))
    return salida


def alinear_cancion(identificador):
    if identificador not in originales:
        raise ValueError(f"No hay letra original para {identificador}.")
    ruta_js = TRANSCRIPCIONES / f"{identificador}.js"
    datos = json.loads(ruta_js.read_text(encoding="utf-8").split(" = ", 1)[1].rstrip(" ;\n"))
    ruta_audio = CACHE / "htdemucs_6s" / identificador / "vocals.wav"
    if not ruta_audio.exists():
        raise FileNotFoundError(f"Falta la voz aislada: {ruta_audio}")

    letras = originales[identificador]
    lineas_anteriores = datos.get("letra", [])
    audio, frecuencia = torchaudio.load(str(ruta_audio))
    audio = audio.mean(dim=0, keepdim=True)
    if frecuencia != bundle.sample_rate:
        audio = torchaudio.functional.resample(audio, frecuencia, bundle.sample_rate)
    duracion = audio.shape[1] / bundle.sample_rate

    palabras = []
    indices = []
    niveles_parentesis = []
    dentro = False
    anterior_por_linea = []
    for num_linea, linea in enumerate(letras):
        palabras_linea = linea.split()
        linea_anterior = lineas_anteriores[num_linea] if num_linea < len(lineas_anteriores) else []
        anterior_por_linea.append(linea_anterior)
        for num_palabra, palabra in enumerate(palabras_linea):
            comienza = "(" in palabra
            termina = ")" in palabra
            if comienza:
                dentro = True
            excluir = dentro
            tokens = unidades(palabra)
            palabras.append(palabra)
            indices.append((num_linea, num_palabra, tokens, excluir))
            if termina:
                dentro = False

    transcripcion = []
    por_palabra = []
    for _, _, tokens, excluir in indices:
        if excluir or not tokens:
            por_palabra.append([])
            continue
        ids = list(range(len(transcripcion), len(transcripcion) + len(tokens)))
        por_palabra.append(ids)
        transcripcion.extend(tokens)
    if not transcripcion:
        raise ValueError(f"No hay palabras alineables en {identificador}.")

    with torch.inference_mode():
        emisiones, _ = modelo(audio)
        tramos = alineador(emisiones[0], tokenizar(transcripcion))
    ratio = audio.shape[1] / emisiones.shape[1] / bundle.sample_rate
    tiempos = [None] * len(palabras)
    confianza = []
    indice_global = 0
    for linea_idx, (linea, linea_anterior) in enumerate(zip(letras, anterior_por_linea)):
        for palabra_idx, _ in enumerate(linea.split()):
            _, _, tokens, excluir = indices[indice_global]
            if excluir or not tokens:
                if palabra_idx < len(linea_anterior):
                    anterior = linea_anterior[palabra_idx]
                    tiempos[indice_global] = [float(anterior[0]), float(anterior[1])]
            else:
                spans = [span for unidad_idx in por_palabra[indice_global]
                         for span in tramos[unidad_idx]]
                if spans:
                    tiempos[indice_global] = [spans[0].start * ratio, spans[-1].end * ratio]
                    confianza.extend(float(span.score) for span in spans)
            indice_global += 1

    # Conserva en los ad-libs entre paréntesis los tiempos previos; interpola solo si faltan.
    for i, tiempo in enumerate(tiempos):
        if tiempo is not None:
            continue
        anterior = next((tiempos[j][1] for j in range(i - 1, -1, -1) if tiempos[j]), 0.0)
        siguiente = next((tiempos[j][0] for j in range(i + 1, len(tiempos)) if tiempos[j]), duracion)
        if siguiente <= anterior:
            siguiente = min(duracion, anterior + 0.16)
        grupo = [j for j in range(i, len(tiempos)) if tiempos[j] is None]
        fin_grupo = next((j for j in grupo if j > i and any(tiempos[k] for k in range(j + 1, len(tiempos)))), i)
        siguiente = next((tiempos[j][0] for j in range(fin_grupo + 1, len(tiempos)) if tiempos[j]), duracion)
        palabras_grupo = [palabras[j] for j in range(i, fin_grupo + 1)]
        paso = max(0.08, (siguiente - anterior) / max(1, len(palabras_grupo)))
        for k, palabra_idx in enumerate(range(i, fin_grupo + 1)):
            if tiempos[palabra_idx] is None:
                inicio = min(duracion - 0.06, anterior + k * paso)
                tiempos[palabra_idx] = [inicio, min(duracion, max(inicio + 0.06, anterior + (k + 1) * paso))]

    salida = []
    cursor = 0
    ultimo_inicio = 0.0
    for linea in letras:
        fila = []
        for palabra in linea.split():
            inicio, fin = tiempos[cursor]
            inicio = min(duracion - 0.06, max(ultimo_inicio, inicio))
            fin = min(duracion, max(inicio + 0.06, fin))
            fila.append([round(inicio, 3), round(fin, 3), palabra])
            ultimo_inicio = inicio
            cursor += 1
        salida.append(fila)

    datos["letra"] = salida
    datos["letraPendiente"] = False
    datos["letraOriginal"] = True
    datos["letraAlineacion"] = "MMS_FA"
    destino = ruta_js.with_suffix(".tmp")
    destino.write_text("window.transcripcionMusicLine = " + json.dumps(
        datos, ensure_ascii=False, separators=(",", ":")) + ";\n", encoding="utf-8")
    destino.replace(ruta_js)
    media = sum(confianza) / len(confianza) if confianza else 0.0
    print(f"{identificador}: {len(palabras)} palabras; confianza media de alineación {media:.2f}.", flush=True)


for cancion in IDS:
    print(f"Alineando {cancion}…", flush=True)
    alinear_cancion(cancion)
