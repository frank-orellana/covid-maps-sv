#!/usr/bin/env python3
"""Genera los archivos reutilizables de datos/ desde los archivos de la app:

    python3 scripts/export_csv.py

- casos_por_municipio.csv y municipios.csv, desde src/data/covid.json
- mapa_municipios.svg, desde src/components/Mapa.vue
"""
import csv
import datetime
import json
import re
import xml.etree.ElementTree as ET
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
DATOS = RAIZ / 'datos'


def escribir(nombre, encabezado, filas):
    with open(DATOS / nombre, 'w', newline='', encoding='utf-8') as f:
        w = csv.writer(f, lineterminator='\n')
        w.writerow(encabezado)
        w.writerows(filas)


def exportar_csv():
    datos = json.loads((RAIZ / 'src/data/covid.json').read_text(encoding='utf-8'))
    fechas = datos['fechas']
    dias = [datetime.date.fromisoformat(f) for f in fechas]
    municipios = sorted(
        ((m, d) for d in datos['departamentos'] for m in d['municipios']),
        key=lambda par: par[0]['codigo'])

    escribir('municipios.csv',
             ['codigo_municipio', 'municipio', 'codigo_departamento', 'departamento', 'poblacion', 'area_km2'],
             ([m['codigo'], m['nombre'], d['codigo'], d['nombre'], m['poblacion'], m['area']]
              for m, d in municipios))

    # Mismo cálculo que src/tools/datos.ts: última fecha con datos en o antes de n días atrás
    def indice_antes(i, n):
        limite = dias[i] - datetime.timedelta(days=n)
        return next((j for j in range(i - 1, -1, -1) if dias[j] <= limite), None)

    previo = [indice_antes(i, 1) for i in range(len(dias))]
    previo15 = [indice_antes(i, 15) for i in range(len(dias))]

    def filas():
        for i, fecha in enumerate(fechas):
            for m, d in municipios:
                serie = datos['casos'][str(m['id'])]
                inicio = len(fechas) - len(serie)

                def acumulado(j):
                    return serie[j - inicio] if j is not None and j >= inicio else 0

                if i >= inicio:
                    casos = acumulado(i)
                    yield [fecha, m['codigo'], d['nombre'], m['nombre'], casos,
                           casos - acumulado(previo[i]), casos - acumulado(previo15[i])]

    escribir('casos_por_municipio.csv',
             ['fecha', 'codigo_municipio', 'departamento', 'municipio',
              'casos_acumulados', 'casos_nuevos', 'casos_15_dias'],
             filas())


def exportar_svg():
    vue = (RAIZ / 'src/components/Mapa.vue').read_text(encoding='utf-8')
    svg = re.search(r'<svg id="mapa".*?</svg>', vue, re.S).group(0)
    # Sin tamaño fijo: se escala según el viewBox
    svg = re.sub(r' (style="width:100%"|width="[^"]*mm"|height="[^"]*mm")', '', svg, count=3)
    ET.fromstring(svg)  # debe ser XML válido
    (DATOS / 'mapa_municipios.svg').write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n' + svg + '\n', encoding='utf-8')


if __name__ == '__main__':
    DATOS.mkdir(exist_ok=True)
    exportar_csv()
    exportar_svg()
