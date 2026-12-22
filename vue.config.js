module.exports = {
  // Rutas relativas: funciona igual en github.io/covid-maps-sv/ y en un dominio propio
  publicPath: './',
  // Los procesos hijos no heredan --openssl-legacy-provider (ver scripts en package.json)
  parallel: false,
}
