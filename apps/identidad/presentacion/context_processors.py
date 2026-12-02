"""Menú según el rol (RF-B5): da a TODAS las plantillas qué opciones ver.

Ojo: ocultar un enlace NO es seguridad. Cada vista igual se protege con
RolRequeridoMixin; esto solo evita mostrar opciones que darían 403.

El menú muestra los roles que la cuenta TIENE, también para el superusuario:
que pueda entrar a todo (RolRequeridoMixin lo deja pasar) no significa que deba
ver el menú de los 4 roles. Así la demo de «permisos por rol» se nota. Solo si
el superusuario no tiene ningún rol (p. ej. recién creado con createsuperuser)
se le muestra el menú de Administrador, para que no quede sin opciones.
"""
from apps.common.choices import RolSistema


def menu_por_rol(request):
    usuario = getattr(request, "user", None)
    if usuario is None or not usuario.is_authenticated:
        return {"menu": {}}

    superusuario_sin_roles = usuario.is_superuser and not usuario.roles

    return {"menu": {
        "es_solicitante": usuario.tiene_rol(RolSistema.SOLICITANTE),
        "es_encargado": usuario.tiene_rol(RolSistema.ENCARGADO),
        "es_supervisor": usuario.tiene_rol(RolSistema.SUPERVISOR),
        "es_admin": usuario.tiene_rol(RolSistema.ADMINISTRADOR) or superusuario_sin_roles,
        "puede_panel": usuario.is_staff,
    }}
