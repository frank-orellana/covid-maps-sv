import { CasosDiarios, Departamento } from '@/model/geo';

// Datos archivados, generados por scripts/export_data.py. Reemplazan al antiguo API REST.
const datos = require('@/data/covid.json') as {
	fechas: string[];
	departamentos: Departamento[];
	casos: { [idMunicipio: string]: number[] };
	muertes: Array<[string, number, number]>;
	pruebas: Array<[string, number, number]>;
};

const DIA_MS = 24 * 60 * 60 * 1000;
const dias = datos.fechas.map(f => Date.parse(f) / DIA_MS);

export const fechas = datos.fechas;
export const departamentos = datos.departamentos;

// Índice de la última fecha con datos en o antes de `n` días previos a fechas[idx].
// Hay dos días sin datos (2020-11-24 y 2020-12-28), por lo que no basta con restar n al índice.
function idxDiasAntes(idx: number, n: number): number {
	let i = idx - 1;
	while (i >= 0 && dias[i] > dias[idx] - n) i--;
	return i;
}
const idxDiaPrevio = dias.map((_, i) => idxDiasAntes(i, 1));
const idx15Dias = dias.map((_, i) => idxDiasAntes(i, 15));

// Las series están alineadas al final de `fechas`: empiezan con el primer caso del municipio
function acumulado(idMunicipio: number, idxFecha: number): number {
	const serie = datos.casos[idMunicipio];
	return serie[idxFecha - (fechas.length - serie.length)] || 0;
}

function registro(idMunicipio: number, idxFecha: number): CasosDiarios {
	const casos = acumulado(idMunicipio, idxFecha);
	return {
		id: idMunicipio * 1000 + idxFecha,
		id_municipio: idMunicipio,
		fecha: fechas[idxFecha],
		casos,
		casos_diarios: casos - acumulado(idMunicipio, idxDiaPrevio[idxFecha]),
		casos_15d: casos - acumulado(idMunicipio, idx15Dias[idxFecha])
	} as CasosDiarios;
}

const primerIdx = (id: number) => fechas.length - datos.casos[id].length;

export function casosPorFecha(fecha: string): CasosDiarios[] {
	const idx = fechas.indexOf(fecha);
	if (idx < 0) return [];
	return Object.keys(datos.casos)
		.map(Number)
		.filter(id => primerIdx(id) <= idx)
		.map(id => registro(id, idx))
		.sort((a, b) => b.casos_diarios - a.casos_diarios);
}

export function historialMunicipio(idMunicipio: number): CasosDiarios[] {
	if (!datos.casos[idMunicipio]) return [];
	return fechas
		.map((_, idx) => idx)
		.slice(primerIdx(idMunicipio))
		.map(idx => registro(idMunicipio, idx));
}

// Promedio de casos nuevos por día de la semana (lunes a domingo), solo con semanas completas
export function promedioPorDiaSemana(): number[] {
	const totales = [0, 0, 0, 0, 0, 0, 0], cantidad = [0, 0, 0, 0, 0, 0, 0];
	fechas.forEach(fecha => {
		if (fecha < '2020-04-06' || fecha > '2021-01-10') return;
		const dia = (new Date(fecha).getUTCDay() + 6) % 7;
		totales[dia] += casosPorFecha(fecha).reduce((p, c) => p + c.casos_diarios, 0);
		cantidad[dia]++;
	});
	return totales.map((t, i) => t / cantidad[i]);
}

export const muertes = datos.muertes
	.map(([date, total_deaths, new_deaths]) => ({ date, total_deaths, new_deaths }));

export const pruebas = datos.pruebas
	.map(([date, total_tests, new_tests]) => ({ date, total_tests, new_tests }));
