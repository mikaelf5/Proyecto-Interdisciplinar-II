"""Ayudantes que comparten las vistas (capa de presentación) de varios módulos."""
from django.contrib.auth import get_user_model


def tiene_rol(usuario, *roles):
    """¿El usuario con sesión tiene alguno de esos roles? El superusuario siempre."""
    return usuario.is_authenticated and (usuario.is_superuser or usuario.tiene_algun_rol(*roles))


def texto_del_error(error):
    """Mensaje para mostrar de una ValidationError (junta todos sus mensajes)."""
    return " ".join(error.messages) if hasattr(error, "messages") else str(error)


def nombres_de_cuentas(cuenta_ids):
    """{cuenta_id: nombres} con la API pública de Django (sin entrar al módulo Identidad)."""
    return {c.pk: c.nombres for c in get_user_model().objects.filter(pk__in=set(cuenta_ids))}
