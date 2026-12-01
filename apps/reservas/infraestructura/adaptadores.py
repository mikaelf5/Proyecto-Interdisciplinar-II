"""
Capa de INFRAESTRUCTURA — adaptadores hacia otros contextos.

Implementan los puertos de dominio/puertos.py llamando a los SERVICIOS de
Identidad y Políticas (nunca a sus tablas desde la lógica de Reservas).
"""
from ..dominio.puertos import IIdentidadPuerto, IPoliticasPuerto
from ..dominio.politicas import politica_por_defecto


class IdentidadAdaptador(IIdentidadPuerto):
    def __init__(self):
        from apps.identidad.fabrica import cuenta_servicio
        self._servicio = cuenta_servicio()

    def habilitacion(self, cuenta_id):
        resultado = self._servicio.consultar_habilitacion(cuenta_id)
        return bool(resultado), resultado.mensaje

    def tipo_usuario(self, cuenta_id):
        return self._servicio.tipo_usuario_de(cuenta_id)


class PoliticasAdaptador(IPoliticasPuerto):
    def __init__(self):
        from apps.politicas.aplicacion.servicios import PoliticaServicioAplicacion
        from apps.politicas.infraestructura.repositorio_django import PoliticaRepositorioImpl
        self._servicio = PoliticaServicioAplicacion(PoliticaRepositorioImpl())

    def politica_para(self, categoria_id, tipo_usuario):
        """Primero la que configuró el administrador (base de datos); si no hay, la del código."""
        return (self._servicio.politica_para(categoria_id, tipo_usuario)
                or self._politica_del_codigo(categoria_id, tipo_usuario))

    @staticmethod
    def _politica_del_codigo(categoria_id, tipo_usuario):
        from apps.catalogo.aplicacion.servicios import CatalogoServicioAplicacion
        categoria = next((c for c in CatalogoServicioAplicacion().listar_categorias()
                          if str(c.id) == str(categoria_id)), None)
        if categoria is None:
            return None
        return politica_por_defecto(categoria.nombre, categoria.es_especial, tipo_usuario)
