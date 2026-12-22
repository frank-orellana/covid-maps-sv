# Casos de COVID-19 por municipio en El Salvador (2020-04-01 a 2021-01-11)

Compilación diaria de los casos confirmados en los 262 municipios (división anterior a la reforma de 2024) y mapa SVG de esos municipios.

*Daily confirmed COVID-19 cases for El Salvador's 262 pre-2024 municipalities, plus an SVG map keyed by municipality code.*

## casos_por_municipio.csv

Una fila por municipio y fecha, a partir del primer caso registrado en cada municipio. UTF-8, separado por comas.

| Columna | Descripción |
|---|---|
| `fecha` | AAAA-MM-DD |
| `codigo_municipio` | Código de 4 dígitos; los 2 primeros son el departamento. Es texto: conserva los ceros a la izquierda |
| `departamento`, `municipio` | Nombres |
| `casos_acumulados` | Casos confirmados acumulados |
| `casos_nuevos` | Diferencia con la fecha anterior disponible |
| `casos_15_dias` | Diferencia con 15 días antes; aproxima los casos activos |

## municipios.csv

Código, nombre, departamento, población y área (km²) de cada municipio.

## mapa_municipios.svg

Cada municipio es un grupo `<g>` cuyo `id` es su `codigo_municipio`, dentro del grupo de su departamento (`id` de 2 dígitos). Los polígonos no tienen relleno, para colorearlos según los datos.

## Limitaciones

- No hay datos del 2020-11-24 ni del 2020-12-28; `casos_nuevos` del día siguiente cubre dos días.
- Hasta el 2020-05-28 no se incluyen los casos importados (117 en esa fecha). Desde el 2020-05-29 la fuente los cuenta dentro de los municipios, lo que produce un salto ese día.
- Algunos acumulados bajan ligeramente por correcciones, así que hay unos pocos `casos_nuevos` negativos.
- Cancasque (1 caso) y San José (19) perdieron su identificación en la base original desde el 2020-12-18. Se restauraron según su último valor conocido.
- Algunos nombres no llevan tilde, como en la base original.

## Fuente y licencia

Casos publicados por el gobierno de El Salvador en covid19.gob.sv, compilados por Franklin Rolando Orellana Pineda.

La compilación y el mapa están bajo [CC BY 4.0](LICENSE). Cita sugerida:

> Franklin Rolando Orellana Pineda. *Casos de COVID-19 por municipio en El Salvador, 2020-2021*. https://github.com/frank-orellana/covid-maps-sv

Los archivos se generan con `python3 scripts/export_csv.py`.
