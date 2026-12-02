"""Regla de las etiquetas automáticas del solicitante (RF-B6).

Función pura: recibe hechos (sanciones vigentes, préstamos devueltos a
tiempo) y decide la etiqueta. No consulta la base de datos, así se prueba
con una sola línea por caso.

Prioridad (de más a menos grave):
    1. BANEADO     -> tiene un baneo vigente.
    2. SANCIONADO  -> tiene una suspensión temporal vigente (sanción por período).
    3. FRECUENTE   -> devolvió a tiempo al menos `umbral_frecuente` préstamos.
    4. NUEVO       -> todo lo demás.

La OBSERVACIÓN es solo una advertencia: no cambia la etiqueta ni le quita la
habilitación al solicitante (sigue visible en el módulo de Sanciones).
"""
from apps.common.choices import EtiquetaEstado

# Valores de TipoSancion (contexto Sanciones).
TIPO_BANEO = "BANEO"
TIPO_SUSPENSION = "SUSPENSION_TEMPORAL"


def calcular_etiqueta(tiene_sancion_activa, sancion_mas_grave, devueltos_a_tiempo, umbral_frecuente):
    # `sancion_mas_grave` ya es la más grave: si es OBSERVACION, no hay baneo ni suspensión.
    if tiene_sancion_activa and sancion_mas_grave == TIPO_BANEO:
        return EtiquetaEstado.BANEADO
    if tiene_sancion_activa and sancion_mas_grave == TIPO_SUSPENSION:
        return EtiquetaEstado.SANCIONADO
    if umbral_frecuente > 0 and devueltos_a_tiempo >= umbral_frecuente:
        return EtiquetaEstado.FRECUENTE
    return EtiquetaEstado.NUEVO