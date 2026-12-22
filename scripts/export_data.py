#!/usr/bin/env python3
"""Exporta el respaldo SQLite a src/data/covid.json (solo biblioteca estándar).

    python3 scripts/export_data.py maps.sqlite owid-covid-data.csv

El CSV es el de Our World in Data (muertes y pruebas nacionales):
https://raw.githubusercontent.com/owid/covid-19-data/master/public/data/owid-covid-data.csv
"""
import csv
import datetime
import json
import sqlite3
import sys
from pathlib import Path

SALIDA = Path(__file__).resolve().parent.parent / 'src' / 'data' / 'covid.json'

# Desde el 2020-12-18 las filas de estos dos municipios perdieron su id_municipio.
# Se reconocen porque repiten el último valor conocido: {casos: nombre}
HUERFANOS_DESDE = '2020-12-18'
HUERFANOS = {1: 'Cancasque', 19: 'San Jose'}


def num(texto):
    return int(float(texto)) if texto else None


def main(sqlite_path, owid_path):
    con = sqlite3.connect(f'file:{sqlite_path}?mode=ro', uri=True)
    con.row_factory = sqlite3.Row

    departamentos, municipio_ids = [], {}
    for d in con.execute('select * from departamentos where id > 0 order by id'):
        municipios = [
            {k: m[k] for k in ('id', 'codigo', 'nombre', 'nombre_simple', 'poblacion', 'area')}
            for m in con.execute('select * from municipios where id_departamento = ? order by id', (d['id'],))
        ]
        municipio_ids.update((m['id'], m['nombre']) for m in municipios)
        departamentos.append({
            **{k: d[k] for k in ('id', 'codigo', 'nombre', 'poblacion', 'area')},
            'municipios': municipios,
        })

    fechas = [r[0] for r in con.execute('select distinct fecha from casos_covid_municipios order by fecha')]
    series = {i: {} for i in municipio_ids}
    huerfanos = []
    # id_municipio = 0 son los casos importados de abril 2020; la app los muestra aparte
    for r in con.execute('select fecha, casos, id_municipio from casos_covid_municipios '
                         'where id_municipio is null or id_municipio > 0'):
        if r['id_municipio'] is None:
            huerfanos.append(r)
        else:
            series[r['id_municipio']][r['fecha']] = r['casos']

    destino = {}
    for casos, nombre in HUERFANOS.items():
        candidatos = [i for i, n in municipio_ids.items()
                      if n == nombre and max(series[i]) < HUERFANOS_DESDE
                      and series[i][max(series[i])] == casos]
        assert len(candidatos) == 1, (nombre, candidatos)
        destino[casos] = candidatos[0]
    for r in huerfanos:
        assert r['fecha'] >= HUERFANOS_DESDE
        series[destino[r['casos']]][r['fecha']] = r['casos']

    # Cada serie va de su primer caso hasta la última fecha, sin huecos:
    # se guarda solo la lista de acumulados, alineada al final de `fechas`.
    casos = {}
    for i, serie in series.items():
        esperadas = fechas[fechas.index(min(serie)):]
        assert sorted(serie) == esperadas, municipio_ids[i]
        casos[i] = [serie[f] for f in esperadas]

    muertes, pruebas = [], []
    with open(owid_path, newline='', encoding='utf-8') as f:
        for r in csv.DictReader(f):
            if r['iso_code'] != 'SLV' or not fechas[0] <= r['date'] <= fechas[-1]:
                continue
            # OWID publica las muertes por semana, acumuladas en el domingo
            if datetime.date.fromisoformat(r['date']).weekday() == 6:
                muertes.append([r['date'], num(r['total_deaths']), num(r['new_deaths'])])
            else:
                assert not num(r['new_deaths']), r['date']
            if r['total_tests'] and r['new_tests']:
                pruebas.append([r['date'], num(r['total_tests']), num(r['new_tests'])])

    SALIDA.parent.mkdir(exist_ok=True)
    SALIDA.write_text(json.dumps({
        'fechas': fechas, 'departamentos': departamentos, 'casos': casos,
        'muertes': muertes, 'pruebas': pruebas,
    }, ensure_ascii=False, separators=(',', ':')) + '\n', encoding='utf-8')
    print(f'{SALIDA}: {len(fechas)} fechas, {len(casos)} municipios, '
          f'{sum(map(len, casos.values()))} registros, {len(huerfanos)} filas recuperadas')


if __name__ == '__main__':
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    main(*sys.argv[1:])
