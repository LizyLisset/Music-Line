"""Actualiza las marcas de voz con Whisper y alinea la letra aportada."""

import json
import sys
from pathlib import Path

import alinear_letra
from faster_whisper import WhisperModel
from transcribir import extraer_letra

GUIAS = Path(__file__).resolve().parent
TRANSCRIPCIONES = GUIAS
CACHE = Path(sys.argv[1]).resolve()
IDS = sys.argv[2:]
if not IDS:
    raise SystemExit("Uso: alinear_todas.py CACHE ID_CANCION [...]")

IDIOMAS = {
    "angel": "es", "chachacha": "es", "circulo_de_amor": "es", "eres": "es",
    "paris": "es", "te_quiero": "es", "tqm": "es", "coraline": "it",
    "chapman": "it", "fairytale": "en", "gossip": "en", "i_want_you_back": "en",
    "mammamia": "en", "billie_jean": "en", "honey_r_u_coming": "en",
    "in_and_out_of_love": "en", "zombie_nene": "en", "senorita": "en",
    "read_your_diary": "en", "i_know_what_you_did_last_summer": "en",
    "the_way_i_loved_you": "en",
}

ALINEADAS = {
    "coraline", "chapman", "fairytale", "paris", "read_your_diary",
    "the_way_i_loved_you",
}

print("Cargando modelo rápido local de Whisper…", flush=True)
modelo = WhisperModel(
    "small", device="cpu", compute_type="int8", cpu_threads=4,
    download_root=str(CACHE / "whisper"),
)
originales = json.loads(alinear_letra.ORIGINALES.read_text(encoding="utf-8"))

for identificador in IDS:
    if identificador in ALINEADAS:
        print(f"{identificador}: conserva alineación forzada MMS_FA", flush=True)
        continue
    archivo = TRANSCRIPCIONES / f"{identificador}.js"
    datos = json.loads(archivo.read_text(encoding="utf-8").split(" = ", 1)[1].rstrip(" ;\n"))
    if datos.get("letraAlineacion") == "Whisper + letra original":
        print(f"{identificador}: alineación revisada previamente", flush=True)
        continue
    print(f"Escuchando la voz de {identificador}…", flush=True)
    ruta_audio = CACHE / "htdemucs_6s" / identificador / "vocals.wav"
    if not ruta_audio.exists():
        raise FileNotFoundError(ruta_audio)
    datos["letra"] = extraer_letra(
        modelo, ruta_audio, datos["duracion"], IDIOMAS.get(identificador),
    )
    datos.pop("letraAlineacion", None)
    temporal = archivo.with_suffix(".tmp")
    temporal.write_text("window.transcripcionMusicLine = " + json.dumps(
        datos, ensure_ascii=False, separators=(",", ":")) + ";\n", encoding="utf-8")
    temporal.replace(archivo)
    resultado, exactas, ancladas, total, inicio, fin = alinear_letra.alinear(
        identificador, originales[identificador], datos,
    )
    datos["letra"] = resultado
    datos["letraPendiente"] = False
    datos["letraOriginal"] = True
    datos["letraAlineacion"] = "Whisper + letra original"
    temporal.write_text("window.transcripcionMusicLine = " + json.dumps(
        datos, ensure_ascii=False, separators=(",", ":")) + ";\n", encoding="utf-8")
    temporal.replace(archivo)
    print(f"{identificador}: {ancladas}/{total} palabras ancladas a Whisper ({exactas} exactas), {inicio:.1f}–{fin:.1f} s", flush=True)
