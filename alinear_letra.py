"""Alinea letras proporcionadas por el usuario con tiempos de voz del MP3."""

import json
import math
import re
import sys
import unicodedata
import xml.etree.ElementTree as ET
from difflib import SequenceMatcher
from pathlib import Path

GUIAS = Path(__file__).resolve().parent
TRANSCRIPCIONES = GUIAS
ORIGINALES = GUIAS / "letras-originales.json"


def normalizar(texto):
    texto = unicodedata.normalize("NFKD", texto.lower())
    texto = "".join(letra for letra in texto if not unicodedata.combining(letra))
    return "".join(letra for letra in texto if letra.isalnum())


def peso(texto):
    silabas = sum(letra in "aeiouyáéíóúü" for letra in texto.lower())
    return max(1, silabas)


def repartir(inicio, fin, palabras):
    if not palabras:
        return []
    if fin <= inicio:
        fin = inicio + 0.08 * len(palabras)
    pesos = [peso(palabra) for palabra in palabras]
    total = sum(pesos)
    salida = []
    cursor = inicio
    for indice, (palabra, valor) in enumerate(zip(palabras, pesos)):
        siguiente = fin if indice == len(palabras) - 1 else cursor + (fin - inicio) * valor / total
        salida.append([round(cursor, 3), round(max(cursor + 0.06, siguiente), 3), palabra])
        cursor = siguiente
    return salida


def limites_vocales(identificador, datos, palabras_asr):
    archivo = TRANSCRIPCIONES / f"{identificador}-vocals.musicxml"
    if archivo.exists():
        raiz = ET.parse(archivo).getroot()
        bpm = float(raiz.findtext(".//per-minute") or 120)
        divisiones = int(raiz.findtext(".//divisions") or 4)
        eventos = []
        parte = raiz.find("part")
        for medida in parte.findall("measure") if parte is not None else []:
            compas = int(medida.get("number", "1")) - 1
            cursor = 0
            nota_previa = 0
            for elemento in medida:
                if elemento.tag in {"backup", "forward"}:
                    paso = int(elemento.findtext("duration") or 0)
                    cursor += (-paso if elemento.tag == "backup" else paso) / divisiones
                elif elemento.tag == "note":
                    duracion = int(elemento.findtext("duration") or 0) / divisiones
                    acorde = elemento.find("chord") is not None
                    inicio = nota_previa if acorde else cursor
                    if elemento.find("pitch") is not None:
                        eventos.append(((compas * 4 + inicio) * 60 / bpm,
                                        (compas * 4 + inicio + duracion) * 60 / bpm))
                    if not acorde:
                        nota_previa = inicio
                        cursor += duracion
        if eventos:
            return min(inicio for inicio, _ in eventos), max(fin for _, fin in eventos)
    if palabras_asr:
        return min(p[0] for p in palabras_asr), max(p[1] for p in palabras_asr)
    return 0.0, float(datos.get("duracion", 0))


def alinear(identificador, lineas, datos):
    palabras_originales = [palabra for linea in lineas for palabra in linea.split()]
    tiempos_asr = [palabra for linea in datos.get("letra", []) for palabra in linea]
    if not palabras_originales:
        raise ValueError("La letra original está vacía.")
    if not tiempos_asr:
        raise ValueError("No hay marcas de tiempo de voz. Primero procesa el audio con --solo-letras.")

    origen = [normalizar(palabra) for palabra in palabras_originales]
    reconocimiento = [normalizar(palabra[2]) for palabra in tiempos_asr]
    n, m = len(origen), len(reconocimiento)
    costes = [[math.inf] * (m + 1) for _ in range(n + 1)]
    pasos = [[None] * (m + 1) for _ in range(n + 1)]
    costes[0][0] = 0.0

    def actualizar(i, j, ni, nj, coste, tipo):
        nuevo = costes[i][j] + coste
        if nuevo < costes[ni][nj]:
            costes[ni][nj] = nuevo
            pasos[ni][nj] = tipo

    for i in range(n + 1):
        for j in range(m + 1):
            if not math.isfinite(costes[i][j]):
                continue
            if i < n:
                actualizar(i, j, i + 1, j, 0.95, ("sin_tiempo", 1, 0, 0.0))
            if j < m:
                actualizar(i, j, i, j + 1, 0.68, ("extra_asr", 0, 1, 0.0))
            for cuenta_origen in (1, 2):
                if i + cuenta_origen > n:
                    continue
                texto_origen = "".join(origen[i:i + cuenta_origen])
                for cuenta_asr in (1, 2, 3, 4):
                    if j + cuenta_asr > m:
                        continue
                    texto_asr = "".join(reconocimiento[j:j + cuenta_asr])
                    if not texto_origen or not texto_asr:
                        continue
                    similitud = SequenceMatcher(None, texto_origen, texto_asr).ratio()
                    if similitud < 0.56:
                        continue
                    exacto = texto_origen == texto_asr
                    coste = (0.01 * (cuenta_origen + cuenta_asr - 2)
                             if exacto else 0.68 + (1 - similitud) * 0.9)
                    actualizar(i, j, i + cuenta_origen, j + cuenta_asr, coste,
                               ("coincide", cuenta_origen, cuenta_asr, similitud))

    anclas = {}
    i, j = n, m
    while i or j:
        paso = pasos[i][j]
        if paso is None:
            break
        tipo, cuenta_origen, cuenta_asr, similitud = paso
        if tipo == "coincide" and similitud >= 0.56:
            primero = tiempos_asr[j - cuenta_asr]
            ultimo = tiempos_asr[j - 1]
            if cuenta_origen == 1:
                anclas[i - 1] = (primero[0], ultimo[1], similitud)
            else:
                trozos = repartir(primero[0], ultimo[1], palabras_originales[i - cuenta_origen:i])
                for k, trozo in enumerate(trozos):
                    anclas[i - cuenta_origen + k] = (trozo[0], trozo[1], similitud)
        i -= cuenta_origen
        j -= cuenta_asr

    vocal_inicio, vocal_fin = limites_vocales(identificador, datos, tiempos_asr)
    indices_ancla = sorted(anclas)
    tiempos = [None] * n
    for indice, (inicio, fin, _) in anclas.items():
        tiempos[indice] = [inicio, fin]

    grupos = []
    anterior = -1
    for siguiente in indices_ancla + [n]:
        primero = anterior + 1
        ultimo = siguiente
        if primero < ultimo:
            inicio = vocal_inicio if anterior < 0 else anclas[anterior][1]
            fin = vocal_fin if siguiente == n else anclas[siguiente][0]
            grupos.append((primero, ultimo, inicio, fin))
        anterior = siguiente
    for primero, ultimo, inicio, fin in grupos:
        repartidos = repartir(inicio, fin, palabras_originales[primero:ultimo])
        for indice, palabra in enumerate(repartidos, primero):
            tiempos[indice] = palabra[:2]

    anterior = vocal_inicio
    limite = float(datos.get("duracion", vocal_fin))
    for intervalo in tiempos:
        inicio, fin = intervalo
        inicio = min(limite - 0.06, max(anterior, inicio))
        fin = min(limite, max(inicio + 0.06, fin))
        intervalo[:] = [inicio, fin]
        anterior = inicio

    resultado = []
    cursor = 0
    for linea in lineas:
        cantidad = len(linea.split())
        fila = []
        for indice in range(cursor, cursor + cantidad):
            inicio, fin = tiempos[indice]
            fila.append([round(inicio, 3), round(fin, 3), palabras_originales[indice]])
        resultado.append(fila)
        cursor += cantidad
    exactas = sum(sim == 1.0 for _, _, sim in anclas.values())
    return resultado, exactas, len(anclas), n, vocal_inicio, vocal_fin


def main():
    identificador = sys.argv[1] if len(sys.argv) > 1 else None
    if not identificador:
        raise SystemExit("Uso: alinear_letra.py ID_CANCION")
    originales = json.loads(ORIGINALES.read_text(encoding="utf-8"))
    if identificador not in originales:
        raise SystemExit(f"No se encontró letra original para {identificador}.")
    archivo = TRANSCRIPCIONES / f"{identificador}.js"
    datos = json.loads(archivo.read_text(encoding="utf-8").split(" = ", 1)[1].rstrip(" ;\n"))
    letra, exactas, ancladas, total, inicio, fin = alinear(identificador, originales[identificador], datos)
    datos["letra"] = letra
    datos["letraPendiente"] = False
    datos["letraOriginal"] = True
    temporal = archivo.with_suffix(".tmp")
    temporal.write_text("window.transcripcionMusicLine = " + json.dumps(
        datos, ensure_ascii=False, separators=(",", ":")) + ";\n", encoding="utf-8")
    temporal.replace(archivo)
    print(f"{identificador}: {total} palabras originales; {ancladas} alineadas con marcas del MP3 ({exactas} exactas); resto distribuido en {inicio:.1f}–{fin:.1f} s.")


if __name__ == "__main__":
    main()
