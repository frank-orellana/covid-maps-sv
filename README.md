# covid-maps-sv

Mapa y gráficos de los casos de COVID-19 por municipio en El Salvador, del 1 de abril de 2020 al 11 de enero de 2021.

Proyecto archivado: es un sitio estático, sin servidor ni base de datos. Todos los datos están en `src/data/covid.json`.

## Desarrollo

```
npm ci
npm run serve
npm run build    # genera dist/
```

Vue está fijado en 2.6.12 a propósito: con Vue 2.7 el mapa pierde los colores.

`vendor/charts.vue2` es una copia de [charts.vue2](https://github.com/frank-orellana/charts.vue2).

## Datos

`covid.json` se generó desde el respaldo SQLite original con `scripts/export_data.py`.

- Los casos por municipio provienen de covid19.gob.sv.
- Las muertes y pruebas nacionales provienen de [Our World in Data](https://github.com/owid/covid-19-data) (CC BY 4.0). Las muertes son semanales.
- No hay datos del 2020-11-24 ni del 2020-12-28. Los casos nuevos del día siguiente se calculan contra el último día disponible.
- Cancasque y San José habían perdido su municipio en la base desde el 2020-12-18; el script los recupera.
- Se usan los 262 municipios anteriores a la reforma de 2024.

## Reutilizar los datos y el mapa

En [`datos/`](datos/) están los casos por municipio en CSV y el mapa en SVG, con su documentación.

## Licencia

- Código: [MIT](LICENSE).
- Mapa y compilación de casos por municipio (`datos/`, y sus copias en `src/data/covid.json` y `src/components/Mapa.vue`): [CC BY 4.0](datos/LICENSE).
- Muertes y pruebas en `src/data/covid.json`: Our World in Data, CC BY 4.0.

## Publicación

Cada push a `master` publica en GitHub Pages (Settings → Pages → Source: **GitHub Actions**).
