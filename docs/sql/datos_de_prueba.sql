-- Datos de prueba de la entrega (sección 7). Pegar en pgAdmin › Query Tool sobre la BD "prestamos".
-- Antes: python manage.py seed_entrega   (en horario de atención, el mismo día de la revisión)

-- 1) Resumen: cada mínimo pedido con lo que hay en la BD
SELECT 'Docentes' AS dato, COUNT(*) AS cantidad, '>= 5' AS minimo
  FROM identidad_perfilsolicitante WHERE tipo = 'DOCENTE'
UNION ALL
SELECT 'Administrativos', COUNT(*), '>= 2'
  FROM identidad_perfilsolicitante WHERE tipo = 'ADMINISTRATIVO'
UNION ALL
SELECT 'Alumnos', COUNT(*), 'todos los del curso'
  FROM identidad_perfilsolicitante WHERE tipo = 'ALUMNO'
UNION ALL
SELECT 'Correos que NO son @unsa.edu.pe', COUNT(*), '0'
  FROM identidad_cuenta WHERE correo NOT ILIKE '%@unsa.edu.pe'
UNION ALL
SELECT 'Artículos', COUNT(*), '20' FROM catalogo_item
UNION ALL
SELECT 'Artículos PRESTADOS', COUNT(*), '5' FROM catalogo_item WHERE estado = 'PRESTADO'
UNION ALL
SELECT 'Préstamos ACTIVOS', COUNT(*), '5' FROM circulacion_prestamo WHERE estado = 'ACTIVO'
UNION ALL
SELECT 'Préstamos DEVUELTOS', COUNT(*), '> 0' FROM circulacion_prestamo WHERE estado = 'DEVUELTO';

-- 2) Personal del sistema (roles guardados en la cuenta)
SELECT correo, nombres, roles
  FROM identidad_cuenta
 WHERE roles && ARRAY['ADMINISTRADOR', 'ENCARGADO', 'SUPERVISOR']::varchar[]
 ORDER BY correo;

-- 3) Artículos por categoría (y cuál es especial)
SELECT c.nombre AS categoria, c.es_especial, COUNT(i.id) AS articulos,
       SUM(CASE WHEN i.estado = 'PRESTADO' THEN 1 ELSE 0 END) AS prestados
  FROM catalogo_categoria c
  LEFT JOIN catalogo_item i ON i.categoria_id = c.id
 GROUP BY c.nombre, c.es_especial
 ORDER BY c.nombre;

-- 4) Los 5 préstamos activos: ítem PRESTADO, reserva ATENDIDA y garantía
SELECT i.codigo, i.estado AS estado_item, cu.correo AS solicitante, ps.tipo,
       r.estado AS estado_reserva, p.garantia_tipo,
       p.fecha_entrega AT TIME ZONE 'America/Lima' AS entrega,
       p.fecha_vencimiento AT TIME ZONE 'America/Lima' AS vence
  FROM circulacion_prestamo p
  JOIN catalogo_item i               ON i.id = p.item_id
  JOIN identidad_cuenta cu           ON cu.id = p.solicitante_id
  JOIN identidad_perfilsolicitante ps ON ps.cuenta_id = cu.id
  JOIN reservas_reserva r            ON r.id = p.reserva_id
 WHERE p.estado = 'ACTIVO'
 ORDER BY i.codigo;
