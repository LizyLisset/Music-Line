"""Extrae un instrumento identificado dentro de la pista agrupada de Demucs."""

import json
import sys
from pathlib import Path

import onnxruntime
from basic_pitch import FilenameSuffix, build_icassp_2022_model_path
from basic_pitch.inference import Model, predict

GUIAS = Path(__file__).resolve().parent
TRANSCRIPCIONES = GUIAS


class ModeloTonal(Model):
    def __init__(self, archivo):
        opciones = onnxruntime.SessionOptions()
        opciones.intra_op_num_threads = 3
        opciones.inter_op_num_threads = 1
        self.model_type = self.MODEL_TYPES.ONNX
        self.model = onnxruntime.InferenceSession(
            str(archivo), sess_options=opciones, providers=["CPUExecutionProvider"],
        )


def main():
    if len(sys.argv) != 4:
        raise SystemExit("Uso: extraer_pista_agrupada.py CACHE CANCION violin|accordion")
    cache, cancion, tipo = Path(sys.argv[1]).resolve(), sys.argv[2], sys.argv[3]
    if (cancion, tipo) not in {("fairytale", "violin"), ("circulo_de_amor", "accordion")}:
        raise SystemExit("Combinación de canción e instrumento no permitida.")
    wav = cache / "htdemucs_6s" / cancion / "other.wav"
    if not wav.exists():
        raise FileNotFoundError(wav)

    tonal = ModeloTonal(build_icassp_2022_model_path(FilenameSuffix.onnx))
    print(f"Extrayendo {tipo} de {cancion}…", flush=True)
    _, _, eventos = predict(
        str(wav), tonal, onset_threshold=0.38, frame_threshold=0.24,
        minimum_note_length=65, melodia_trick=False,
    )
    datos_path = TRANSCRIPCIONES / f"{cancion}.js"
    datos = json.loads(datos_path.read_text(encoding="utf-8").split(" = ", 1)[1].rstrip(" ;\n"))
    limite = datos["duracion"]
    notas = sorted([
        [round(float(inicio), 3), round(min(float(fin), limite) - float(inicio), 3), int(tono)]
        for inicio, fin, tono, _, _ in eventos
        if 0 <= inicio < limite and min(fin, limite) > inicio
        and (tipo != "violin" or 55 <= int(tono) <= 100)
    ])
    if not notas:
        raise SystemExit(f"No se detectaron notas para {tipo} en {cancion}.")
    pista = {"id": tipo, "nombre": "Violín" if tipo == "violin" else "Acordeón", "notas": notas}
    datos["pistas"] = [p for p in datos["pistas"] if p["id"] != tipo]
    datos["pistas"].append(pista)
    if tipo == "violin":
        datos["pistas"].sort(key=lambda p: 0 if p["id"] == "violin" else 1)
    temporal = datos_path.with_suffix(".tmp")
    temporal.write_text("window.transcripcionMusicLine = " + json.dumps(
        datos, ensure_ascii=False, separators=(",", ":")) + ";\n", encoding="utf-8")
    temporal.replace(datos_path)
    print(f"{pista['nombre']}: {len(notas)} notas; rango MIDI {min(n[2] for n in notas)}–{max(n[2] for n in notas)}.", flush=True)


if __name__ == "__main__":
    main()
