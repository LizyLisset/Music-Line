"""Exporta cada pista a MusicXML con ritmo cuantizado."""

from collections import defaultdict
from xml.etree import ElementTree as ET

DIVISIONES = 4
COMPAS = DIVISIONES * 4
FIGURAS = [(16, "whole"), (8, "half"), (4, "quarter"), (2, "eighth"), (1, "16th")]
NOMBRES = "CCDDEFFGGAAB"
ALTERACIONES = {1, 3, 6, 8, 10}
GOLPES = {36: ("F", 4), 38: ("C", 5), 42: ("G", 5)}


def nodo(padre, nombre, texto=None, **atributos):
    elemento = ET.SubElement(padre, nombre, atributos)
    if texto is not None:
        elemento.text = str(texto)
    return elemento


def dividir(duracion):
    for unidades, figura in FIGURAS:
        while duracion >= unidades:
            yield unidades, figura
            duracion -= unidades


def escribir_evento(compas, voz, duracion, figura, alturas, antes, despues, bateria):
    for indice, midi in enumerate(alturas or (None,)):
        nota = nodo(compas, "note")
        if indice:
            nodo(nota, "chord")
        if midi is None:
            nodo(nota, "rest")
        elif bateria:
            golpe = nodo(nota, "unpitched")
            paso, octava = GOLPES[midi]
            nodo(golpe, "display-step", paso)
            nodo(golpe, "display-octave", octava)
        else:
            altura = nodo(nota, "pitch")
            paso = midi % 12
            nodo(altura, "step", NOMBRES[paso])
            if paso in ALTERACIONES:
                nodo(altura, "alter", 1)
            nodo(altura, "octave", midi // 12 - 1)
        nodo(nota, "duration", duracion)
        ligaduras = []
        if midi is not None and not bateria:
            ligaduras = (["stop"] if antes else []) + (["start"] if despues else [])
            for tipo in ligaduras:
                nodo(nota, "tie", type=tipo)
        nodo(nota, "voice", voz)
        nodo(nota, "type", figura)
        if bateria and midi == 42:
            nodo(nota, "notehead", "x")
        if ligaduras:
            marcas = nodo(nota, "notations")
            for tipo in ligaduras:
                nodo(marcas, "tied", type=tipo)


def fragmento(compas, voz, duracion, alturas=(), antes=False, despues=False, bateria=False):
    total = duracion
    for unidades, figura in dividir(total):
        escribir_evento(compas, voz, unidades, figura, alturas, antes or duracion < total,
                        despues or duracion > unidades, bateria)
        duracion -= unidades


def exportar(destino, titulo, pista, bpm, duracion):
    bateria = pista["id"] == "drums"
    escala = bpm * DIVISIONES / 60
    acordes = defaultdict(set)
    for comienzo, largo, midi in pista["notas"]:
        inicio = round(comienzo * escala)
        fin = inicio + 1 if bateria else max(inicio + 1, round((comienzo + largo) * escala))
        acordes[inicio, fin].add(midi)
    voces = []
    for (inicio, fin), alturas in sorted(acordes.items()):
        for voz in voces:
            if voz[-1][1] <= inicio:
                voz.append((inicio, fin, sorted(alturas)))
                break
        else:
            voces.append([(inicio, fin, sorted(alturas))])

    raiz = ET.Element("score-partwise", version="4.0")
    nodo(nodo(raiz, "work"), "work-title", titulo)
    nodo(nodo(raiz, "identification"), "creator", "Transcripción automática", type="arranger")
    lista = nodo(raiz, "part-list")
    ficha = nodo(lista, "score-part", id="P1")
    nodo(ficha, "part-name", pista["nombre"])
    parte = nodo(raiz, "part", id="P1")
    fin_total = max(round(duracion * escala), max(fin for _, fin in acordes))
    por_compas = defaultdict(list)
    for numero, voz in enumerate(voces, 1):
        for inicio, fin, alturas in voz:
            for indice in range(inicio // COMPAS, (fin - 1) // COMPAS + 1):
                base = indice * COMPAS
                corte_inicio = max(base, inicio)
                corte_fin = min(base + COMPAS, fin)
                por_compas[indice, numero].append((
                    corte_inicio - base, corte_fin - base, alturas, corte_inicio > inicio, corte_fin < fin,
                ))
    for indice in range((fin_total + COMPAS - 1) // COMPAS):
        compas = nodo(parte, "measure", number=str(indice + 1))
        if indice == 0:
            atributos = nodo(compas, "attributes")
            nodo(atributos, "divisions", DIVISIONES)
            tiempo = nodo(atributos, "time")
            nodo(tiempo, "beats", 4)
            nodo(tiempo, "beat-type", 4)
            clave = nodo(atributos, "clef")
            grave = pista["id"] == "bass"
            nodo(clave, "sign", "percussion" if bateria else "F" if grave else "G")
            if not bateria:
                nodo(clave, "line", 4 if grave else 2)
            direccion = nodo(compas, "direction", placement="above")
            tempo = nodo(nodo(direccion, "direction-type"), "metronome")
            nodo(tempo, "beat-unit", "quarter")
            nodo(tempo, "per-minute", round(bpm, 1))
            nodo(direccion, "sound", tempo=str(round(bpm, 1)))
        for numero in range(1, len(voces) + 1):
            eventos = por_compas[indice, numero]
            if numero > 1 and not eventos:
                continue
            if numero > 1:
                nodo(nodo(compas, "backup"), "duration", COMPAS)
            posicion = 0
            for inicio, fin, alturas, antes, despues in eventos:
                fragmento(compas, numero, inicio - posicion)
                fragmento(compas, numero, fin - inicio, alturas, antes, despues, bateria)
                posicion = fin
            fragmento(compas, numero, COMPAS - posicion)
    temporal = destino.with_suffix(".tmp")
    ET.ElementTree(raiz).write(temporal, encoding="utf-8", xml_declaration=True)
    temporal.replace(destino)
