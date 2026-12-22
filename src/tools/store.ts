import { CasosDiarios, Municipio, Departamento } from '@/model/geo';
import * as datos from './datos';

class Store {
	private _municipios: Map<number, Municipio> | undefined;
	private _listaCasosDiariosFecha = new Map<string, CasosDiarios[]>();
	private _histCasosDiariosMunis = new Map<number, CasosDiarios[]>();

	async getFechasCasos() : Promise<string[]> {
		return datos.fechas;
	}

	async obtenerCasosDiarios(fecString: string): Promise<CasosDiarios[]>{
		let casos = this._listaCasosDiariosFecha.get(fecString);
		if(casos == undefined) {
			const munis = await this.getMunicipios();
			casos = datos.casosPorFecha(fecString).map(c => ({
				...c,
				municipio: munis.get(c.id_municipio) as Municipio
			}));
			this._listaCasosDiariosFecha.set(fecString, casos);
		}
		return casos;
	}

	async getMunicipios() : Promise<Map<number,Municipio>>{
		if(this._municipios) return this._municipios;

		const munis = new Map<number, Municipio>();
		for (const d of datos.departamentos) {
			for (const m of d.municipios) {
				m.departamento = d;
				munis.set(m.id, m);
			}
		}
		this._municipios = munis;
		return munis;
	}

	async getDepartamentos() : Promise<Departamento[]>{
		return datos.departamentos;
	}

	async getHistCasosDiariosMunicipio(idMunicipio: number): Promise<CasosDiarios[]> {
		let casos = this._histCasosDiariosMunis.get(idMunicipio);
		if (casos == undefined) {
			casos = datos.historialMunicipio(idMunicipio);
			this._histCasosDiariosMunis.set(idMunicipio, casos);
		}
		return casos;
	}

	async getMuertes() {
		return datos.muertes;
	}

	async getPruebas() {
		return datos.pruebas;
	}

	async getPromedioCasosDiarios(): Promise<number[]> {
		return datos.promedioPorDiaSemana();
	}
}

const store = new Store();
export default store;
