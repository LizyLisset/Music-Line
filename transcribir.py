"""Extrae notas y palabras con tiempos de los MP3 originales.

Requiere Demucs, Basic Pitch (ONNX), faster-whisper e imageio-ffmpeg.
Los WAV intermedios y los modelos se guardan fuera de las páginas.
"""

import argparse
import json
import os
from pathlib import Path
import subprocess
import sys
import time

sys.dont_write_bytecode = True

os.environ.setdefault("KMP_DUPLICATE_LIB_OK", "TRUE")
os.environ.setdefault("OMP_NUM_THREADS", "4")
os.environ.setdefault("MKL_NUM_THREADS", "4")

import imageio_ffmpeg
import numpy as np
from scipy import signal

GUIAS = Path(__file__).resolve().parent
AUDIOS = GUIAS
IDIOMAS = {
    "angel": "es", "chachacha": "es", "circulo_de_amor": "es", "eres": "es",
    "paris": "es", "te_quiero": "es", "tqm": "es", "coraline": "it",
    "chapman": "it",
}
ETIQUETAS = {
    "vocals": "Voz", "bass": "Bajo", "guitar": "Guitarra", "piano": "Piano",
    "other": "Otros instrumentos (pista agrupada)", "drums": "Batería y percusión",
}


def decodificar(archivo, frecuencia):
    return np.frombuffer(subprocess.check_output([
        imageio_ffmpeg.get_ffmpeg_exe(), "-v", "error", "-i", str(archivo),
        "-ac", "1", "-ar", str(frecuencia), "-f", "f32le", "-",
    ]), dtype="<f4")


def percusion(archivo):
    muestra = decodificar(archivo, 22050)
    frecuencias, tiempos, espectro = signal.stft(
        muestra, 22050, nperseg=1024, noverlap=896,
    )
    bandas = np.array([
        np.sum(abs(espectro[(frecuencias >= grave) & (frecuencias < agudo)]) ** 2, axis=0)
        for grave, agudo in [(30, 140), (140, 2500), (4500, 10500)]
    ])
    ataques = np.maximum(np.diff(np.log1p(1000 * bandas), prepend=0), 0)
    eventos = []
    for nota, banda in zip((36, 38, 42), ataques):
        nivel = float(np.quantile(banda, 0.98))
        if nivel < 0.015:
            continue
        picos, _ = signal.find_peaks(banda, prominence=nivel * 0.6, distance=11)
        eventos.extend([round(float(tiempos[pico]), 3), 0.085, nota] for pico in picos)
    return sorted(eventos)


def extraer_letra(modelo, ruta, duracion, idioma):
    segmentos, _ = modelo.transcribe(
        str(ruta), language=idioma, word_timestamps=True,
        beam_size=3, condition_on_previous_text=False, vad_filter=False,
    )
    lineas = []
    for segmento in segmentos:
        palabras = [
            [round(palabra.start, 3), round(min(duracion, palabra.end), 3), palabra.word.strip()]
            for palabra in segmento.words or []
            if palabra.word.strip() and 0 <= palabra.start < palabra.end and palabra.start < duracion
        ]
        if palabras:
            lineas.append(palabras)
    return lineas


def extraer_letra_pytorch(modelo, ruta, duracion, idioma):
    resultado = modelo.transcribe(
        decodificar(ruta, 16000).copy(), language=idioma, word_timestamps=True,
        fp16=False, verbose=None, condition_on_previous_text=False,
    )
    lineas = []
    for segmento in resultado["segments"]:
        palabras = [
            [round(palabra["start"], 3), round(min(duracion, palabra["end"]), 3), palabra["word"].strip()]
            for palabra in segmento.get("words", [])
            if palabra["word"].strip() and 0 <= palabra["start"] < min(palabra["end"], duracion)
        ]
        if palabras:
            lineas.append(palabras)
    return lineas


def archivo_wav_temporal(audio, carpeta, cancion):
    destino = carpeta / (cancion + "-voz.wav")
    if not destino.exists():
        wav = decodificar(audio, 16000)
        subprocess.run([
            imageio_ffmpeg.get_ffmpeg_exe(), "-y", "-v", "error",
            "-f", "f32le", "-ar", "16000", "-ac", "1", "-i", "pipe:0",
            "-c:a", "pcm_s16le", str(destino),
        ], input=wav.tobytes(), check=True)
    return destino


def transcribir(archivo, cache, tonal, dispositivo):
    from basic_pitch.inference import predict

    instrumental = archivo.stem == "mia_sebastians_theme"
    mezcla = decodificar(archivo, 8000)
    duracion = round(len(mezcla) / 8000, 3)
    referencia = float(np.sqrt(np.mean(mezcla ** 2)))
    if instrumental:
        pistas = {"piano": archivo}
    else:
        separadas = cache / "htdemucs_6s" / archivo.stem
        if not all((separadas / (pista + ".wav")).exists() for pista in ETIQUETAS):
            print("  Separando instrumentos y voz", flush=True)
            subprocess.run([
                sys.executable, "-m", "demucs", "-n", "htdemucs_6s",
                "-d", dispositivo, "--shifts", "0", "-j", "1",
                "-o", str(cache), str(archivo),
            ], check=True)
        pistas = {pista: separadas / (pista + ".wav") for pista in ETIQUETAS}

    partituras = []
    for clave, ruta in pistas.items():
        # La voz se usa para alinear la letra, no se ofrece como instrumento.
        # En Fairytale la pista agrupada contiene el violín principal; en Círculo de amor, el acordeón.
        # Las otras mezclas "other" no se presentan como un instrumento concreto.
        if clave == "vocals" or (clave == "other" and archivo.stem not in {"fairytale", "circulo_de_amor"}):
            continue
        canal = decodificar(ruta, 4000)
        if float(np.sqrt(np.mean(canal ** 2))) < referencia * 0.045:
            continue
        print(f"  Detectando notas: {ETIQUETAS[clave]}", flush=True)
        if clave == "drums":
            notas = percusion(ruta)
        else:
            es_pista_agrupada = clave == "other"
            _, _, eventos = predict(
                str(ruta), tonal,
                onset_threshold=0.38 if es_pista_agrupada else 0.53,
                frame_threshold=0.24 if es_pista_agrupada else 0.32,
                minimum_note_length=65 if es_pista_agrupada else 91,
                maximum_frequency=360 if clave == "bass" else None,
                melodia_trick=clave not in {"bass", "vocals", "other"},
            )
            notas = sorted([
                [round(inicio, 3), round(min(fin, duracion) - inicio, 3), int(tono)]
                for inicio, fin, tono, _, _ in eventos
                if 0 <= inicio < duracion and min(fin, duracion) > inicio
            ])
            if archivo.stem == "fairytale" and clave == "other":
                # Limita la mezcla al registro habitual del violín para evitar graves de acompañamiento.
                notas = [nota for nota in notas if 55 <= nota[2] <= 100]
        if notas:
            identificador = (
                "ukulele" if archivo.stem == "chachacha" and clave == "guitar"
                else "violin" if archivo.stem == "fairytale" and clave == "other"
                else "accordion" if archivo.stem == "circulo_de_amor" and clave == "other"
                else clave
            )
            nombre = {"ukulele": "Ukelele", "violin": "Violín", "accordion": "Acordeón"}.get(identificador, ETIQUETAS[clave])
            partituras.append({"id": identificador, "nombre": nombre, "notas": notas})

    return {
        "duracion": duracion,
        "instrumental": instrumental,
        "pistas": partituras,
        "letra": [],
        "letraPendiente": not instrumental,
    }


def guardar(destino, datos):
    temporal = destino.with_suffix(".tmp")
    temporal.write_text(
        "window.transcripcionMusicLine = " + json.dumps(datos, ensure_ascii=False, separators=(",", ":")) + ";\n",
        encoding="utf-8",
    )
    temporal.replace(destino)


def disponibles(archivos, carpeta, esperar):
    if not esperar:
        yield from archivos
        return
    pendientes = list(archivos)
    limite = time.monotonic() + esperar
    while pendientes:
        for archivo in pendientes[:]:
            if (carpeta / (archivo.stem + ".js")).exists():
                pendientes.remove(archivo)
                yield archivo
        if pendientes:
            if time.monotonic() >= limite:
                raise SystemExit("Faltan partituras para: " + ", ".join(p.stem for p in pendientes))
            time.sleep(8)


def main():
    opciones = argparse.ArgumentParser()
    opciones.add_argument("--cache", type=Path, required=True)
    opciones.add_argument("--modelo-voz", default="small")
    opciones.add_argument("--motor-voz", choices=("ctranslate2", "pytorch"), default="ctranslate2")
    opciones.add_argument("--dispositivo", default="cpu")
    opciones.add_argument("--reprocesar", action="store_true")
    fases = opciones.add_mutually_exclusive_group()
    fases.add_argument("--solo-partituras", action="store_true")
    fases.add_argument("--solo-letras", action="store_true")
    opciones.add_argument("--esperar-partituras", type=int, default=0, metavar="SEGUNDOS")
    opciones.add_argument("canciones", nargs="*")
    args = opciones.parse_args()
    cache = args.cache.resolve()
    cache.mkdir(parents=True, exist_ok=True)
    os.environ["TORCH_HOME"] = str(cache / "torch")
    # Demucs localiza ffmpeg por nombre en Windows cuando torchaudio requiere un fallback.
    ffmpeg = cache / "ffmpeg.exe"
    if not ffmpeg.exists():
        import shutil
        shutil.copyfile(imageio_ffmpeg.get_ffmpeg_exe(), ffmpeg)
    os.environ["PATH"] = str(cache) + os.pathsep + os.environ["PATH"]

    import onnxruntime
    from basic_pitch import FilenameSuffix, build_icassp_2022_model_path
    from basic_pitch.inference import Model

    archivos = [AUDIOS / (cancion + ".mp3") for cancion in args.canciones] or sorted(AUDIOS.glob("*.mp3"))
    carpeta = GUIAS
    carpeta.mkdir(exist_ok=True)
    class ModeloTonal(Model):
        def __init__(self, modelo):
            configuracion = onnxruntime.SessionOptions()
            configuracion.intra_op_num_threads = 3
            configuracion.inter_op_num_threads = 1
            self.model_type = self.MODEL_TYPES.ONNX
            self.model = onnxruntime.InferenceSession(
                str(modelo), sess_options=configuracion, providers=["CPUExecutionProvider"],
            )

    tonal = None if args.solo_letras else ModeloTonal(build_icassp_2022_model_path(FilenameSuffix.onnx))
    voz = None
    fallos = []
    for archivo in disponibles(archivos, carpeta, args.esperar_partituras if args.solo_letras else 0):
        destino = carpeta / (archivo.stem + ".js")
        try:
            if not archivo.exists():
                raise FileNotFoundError(archivo)
            if destino.exists() and (not args.reprocesar or args.solo_letras):
                datos = json.loads(destino.read_text(encoding="utf-8").partition(" = ")[2].strip().removesuffix(";"))
            elif args.solo_letras:
                continue
            else:
                print(f"Procesando {archivo.name}", flush=True)
                datos = transcribir(archivo, cache, tonal, args.dispositivo)
                guardar(destino, datos)
                print(f"{archivo.name}: {len(datos['pistas'])} pistas", flush=True)
            if not args.solo_partituras and not datos["instrumental"] and (
                datos.get("letraPendiente") or args.reprocesar
            ):
                if voz is None:
                    if args.motor_voz == "pytorch":
                        import torch
                        import whisper
                        torch.set_num_threads(4)
                        voz = whisper.load_model(
                            args.modelo_voz, device="cpu", download_root=str(cache / "whisper-pytorch"),
                        )
                    else:
                        from faster_whisper import WhisperModel
                        voz = WhisperModel(
                            args.modelo_voz, device="cpu", compute_type="int8", cpu_threads=4,
                            download_root=str(cache / "whisper"),
                        )
                print(f"Alineando palabras de {archivo.name}", flush=True)
                ruta = cache / "htdemucs_6s" / archivo.stem / "vocals.wav"
                if not ruta.exists():
                    ruta = archivo_wav_temporal(archivo, cache, archivo.stem)
                idioma = IDIOMAS.get(archivo.stem, "en" if archivo.stem != "zombie_nene" else None)
                extraer = extraer_letra_pytorch if args.motor_voz == "pytorch" else extraer_letra
                datos["letra"] = extraer(voz, ruta, datos["duracion"], idioma)
                datos["letraPendiente"] = False
                guardar(destino, datos)
                print(f"{archivo.name}: {len(datos['letra'])} segmentos de voz", flush=True)
        except Exception as error:
            fallos.append(archivo.name)
            print(f"{archivo.name}: {error}", file=sys.stderr, flush=True)
    if fallos:
        raise SystemExit("Archivos pendientes: " + ", ".join(fallos))


if __name__ == "__main__":
    main()
