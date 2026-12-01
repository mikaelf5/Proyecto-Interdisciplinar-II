# Depuración: código que no se usa

Revisión del 30/11/2026. Se buscó cada función, clase, módulo y plantilla de `apps/` y se contó
dónde se nombra (código, plantillas y pruebas). Las clases de `admin.py`, `apps.py`, los
`Meta`, `get`/`post`, comandos, etc. se descartaron: Django las usa solo.

## ¿Se usa el BC de Políticas?

**Sí.** Es la fuente de las reglas por categoría × tipo de usuario (tabla `politicas_politicaprestamo`,
editable en Configuración › Políticas). La leen:

| Quién | Dónde | Para qué |
|:--|:--|:--|
| Reservas | `reservas/infraestructura/adaptadores.py` → `PoliticasAdaptador.politica_para` | duración máxima, antelación y límites al reservar |
| Circulación | `circulacion/aplicacion/servicios.py` (`self.politicas.politica_para`) | vencimiento al entregar y `permite_renovar` al renovar |

Lo que puede confundir: Reservas también tiene reglas **en el código**
(`reservas/dominio/politicas.py`). No son otra fuente: son el *respaldo* que se usa solo si la
categoría no tiene política en la BD. Circulación **no** tiene ese respaldo: sin política en la BD,
la entrega falla con «No existe una política aplicable». Por eso `seed_entrega` guarda en la BD esas
mismas reglas del código para las 3 categorías: una sola fuente de valores. Si alguien crea una categoría
nueva en `/admin/`, debe crearle también sus 3 políticas (una por tipo de usuario) en Configuración › Políticas.

Dentro de Políticas sí sobra: `PoliticaServicioAplicacion.validar_plazo`, `PoliticaPrestamo.validar_plazo`
y `PoliticaPrestamo.calcular_vencimiento` (nadie los llama; el vencimiento lo calcula Circulación con la
hora de fin de la reserva), `politicas/views.py` (vacío) y la carpeta vacía `politicas/presentacion/`.

## Ya quitado

| Qué | Por qué |
|:--|:--|
| `NotificacionServicioAplicacion.recordar_vencimientos` (y su método abstracto) | Solo lanzaba `NotImplementedError`. Los recordatorios ya los envía Sanciones con `revisar_vencimientos`. |
| Comandos `seed_demo`, `seed_catalogo` y `seed_cuentas` | Los reemplaza `seed_entrega` (con `seed_unsa`). Creaban cuentas `@demo.pe` y tenían su propia tabla de políticas. Las categorías ahora están en `seed_entrega` y las políticas salen de `reservas/dominio/politicas.py`. |
| `crear_cuentas_prueba.py` y `datos_reportes.py` (raíz) | Los cubre `seed_entrega`. `datos_reportes.py` ya no funcionaba (buscaba `admin@demo.pe`) y borraba todos los préstamos. |
| `sanciones/demo.py` | Solo lo usaba una prueba; las sanciones de ejemplo ya las deja `seed_entrega`. |

## Para que cada dueño decida (no se tocó)

### Circulación — Marving
El modelo viejo **`Solicitud`** quedó de antes de que existiera Reservas; hoy todo el flujo usa
`reservas.Reserva`. Arrastra:

- `circulacion/dominio/models.py`: clase `Solicitud` (con `aprobar_como_supervisor`, `requiere_supervisor`…)
- `common/choices.py`: `EstadoSolicitud`
- `circulacion/presentacion/forms.py`: `SolicitudForm` · `circulacion/forms.py` (solo la reexporta)
- `circulacion/aplicacion/dtos.py`: `SolicitudDTO` · `circulacion/admin.py`: `SolicitudAdmin`
- Plantillas sin vista: `circulacion/solicitud_detail.html`, `solicitud_form.html`, `solicitud_list.html`

Quitar el modelo necesita `python manage.py makemigrations circulacion` (borra la tabla
`circulacion_solicitud`) y quitar la línea `Solicitud.objects…delete()` de `seed_entrega._quitar_cuentas_demo`.

Además:
- `circulacion/services.py`: reexporta clases y nadie lo importa.
- `circulacion/dominio/servicios.py` → `ServicioDeElegibilidad`: solo lo usa una prueba; el parámetro
  `elegibilidad` de `PrestamoServicioAplicacion` se guarda y nunca se usa.
- `IPrestamoRepositorio.obtener_por_id`: copia de `buscar_por_id`, sin uso.

### Identidad — Nat
- `Cuenta.es_personal()` y `Cuenta.cambiar_password()`: sin uso (se usa `set_password` de Django).

### Sanciones, Pérdidas y Reportes — Estrella
- `CasoPerdidaServicio.item_perdido`: sin uso (se usa `items_perdidos`).

### Catálogo y Reservas — Micaela
- `AsignadorDeCola.siguiente`: solo lo usa su prueba.

## Revisión de clean code y SOLID

### Corregido en Catálogo, Reservas y Notificaciones (Micaela)

| Qué había | Qué se hizo | Principio |
|:--|:--|:--|
| Pantalla «Agenda» aparte, que repetía la disponibilidad del detalle del ítem | Se borró (`AgendaView`, `agenda.html`, su URL). Su parte útil (quién reservó, lista de espera y «Anular») pasó al detalle del ítem, con selector de fecha | Menos código, una sola pantalla por tarea |
| `_tiene_rol`, `_errores` y `_nombres` copiados en las vistas de Catálogo y de Reservas | Una sola versión en `common/vistas.py` (`tiene_rol`, `texto_del_error`, `nombres_de_cuentas`) | DRY |
| `liberar` declarado dos veces en `IReservaServicio` | Se dejó una | Interfaz limpia |
| Comentario suelto `#Los utliza prestamos` en `Reserva` (con falta y fuera de lugar) | Se quitó; los docstrings ya lo dicen | Comentarios que suman |
| Adaptadores de Reservas con ramas `getattr(...)` «mientras Natalie / Marving publican…» | Los servicios ya existen: se llaman directo y se borraron las ramas muertas | Código muerto |
| `_verificar_franja_libre` de 33 líneas que detectaba el choque y buscaba alternativos | Se partió: `_alternativos_libres` busca los otros ítems | SRP, funciones cortas |
| Los ítems alternativos se calculaban pero la pantalla no los mostraba | «Reservar» los muestra con enlace cuando el horario está ocupado | Nada calculado en vano |
| `INotificacionServicio` sin `reintentar` ni `mis_notificaciones`, que sí se usan | Se agregaron a la interfaz | Contrato completo (DIP) |

### Para los demás (no se tocó)

**Imports sin usar** (salen con `python -m pyflakes apps`; los avisos de `models.py` y `urls.py` son puentes de Django y están bien):
`circulacion/aplicacion/servicios.py` (`timedelta`), `circulacion/tests.py` (`date`, `SimpleTestCase`, `TipoNotificacion` dos veces),
`sanciones/views.py` (`LEVANTADA`), `sanciones/tests/test_vencimientos.py` (`uuid`), `perdidas/tests/test_perdidas.py` (`Prestamo`),
`reportes/tests/test_reportes.py` (`PermissionDenied`), `politicas/views.py` (archivo vacío con `# Create your views here.`).

**Circulación — Marving**
- Comentarios que repiten el código línea por línea (`# Buscar la reserva.`, `# Registrar auditoría.`…; uno aparece dos veces
  sobre líneas distintas). El nombre del método ya lo dice: se pueden borrar.
- `registrar_entrega` tiene 149 líneas, `registrar_devolucion` 84 y `renovar` 69. Conviene partirlas en pasos con nombre
  (`_validar_entrega`, `_crear_prestamo`, …), como `crear()` de Reservas (SRP).
- El dominio guarda solo (`self.save()` en `Solicitud` y `Prestamo`): en el resto del sistema guarda el repositorio.

**Pérdidas — Estrella**
- `CasoPerdida.cerrar_prestamo` dice «Stub… cuando se implemente», pero sí se usa; el docstring confunde. Además hace `self.save()`
  en el dominio (debería guardar el repositorio).
- `perdidas/views.py` tiene su propio `_nombres_de`: puede usar `common/vistas.nombres_de_cuentas`.

**Reportes — Estrella:** `historiales.de_persona` (76 líneas) y `exportador.a_pdf` (54) se pueden partir.

**Identidad — Nat:** `registro._validar` (58 líneas) y `registro.aprobar` (54) se pueden partir.
