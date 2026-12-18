# Métricas de Tickets y Correos (PBIP)

Proyecto Power BI (.pbip, TMDL + PBIR) que replica el diseño de referencia.

## Abrir
1. Dejar `metricas_tickets_correo.xlsx` en `C:\Users\nmunozm\Documents\Tickets SAP mesa de ayuda\power bi\BASES\` (ruta ya configurada en el parámetro `RutaExcel`).
2. Abrir `TicketsCorreo.pbip` en Power BI Desktop (vista previa PBIR/TMDL habilitada si la versión lo pide).
3. Si el xlsx está en otra ruta: Transformar datos > Administrar parámetros > `RutaExcel`.
4. Cerrar y aplicar / Actualizar.
5. Opcional: Archivo > Guardar como `.pbix`.

## Páginas
1. **Resumen**: correos recibidos, promedio mensual, tema principal, derivaciones; correos por mes; correos por tema; matriz tema × mes con cantidad y % del mes.
2. **Temas en detalle**: participación 100% por mes, tendencia por tema, peso de cada tema (treemap), ranking de temas, usuarios distintos por tema.
3. **Usuarios por tema**: usuarios que escriben, correos por usuario, usuario que más escribe; Top 15 usuarios apilado por tema; matriz usuario → tema por mes; detalle.
Segmentadores Mes (todas las páginas) y Tema (páginas 2 y 3) sincronizados.

## Modelo
- `Tickets` (hechos): hoja `Datos` del xlsx. TEMA vacío → "Sin tema".
- `Calendario` (dimensión, tabla DAX): mes inicial a fin de mes final de `Tickets[FECHA]`. Relación 1:* `Calendario[Fecha]` → `Tickets[FECHA]`.
- Auto fecha/hora desactivado.

## Definición
Cada ticket = un correo recibido en la casilla de la mesa de ayuda. Motivo = TEMA.

## Medidas principales
- Correos recibidos = `COUNTROWS ( Tickets )`
- % del mes = `DIVIDE ( [Correos recibidos], CALCULATE ( [Correos recibidos], REMOVEFILTERS ( Tickets[TEMA] ) ) )`
- % del total, Promedio mensual, Tema principal, Usuario que más escribe, Usuarios que escriben, Correos por usuario, Días promedio de atención, Derivaciones a otras áreas.

## Valores de control
Correos 7.705 · Promedio mensual 1.101 · Tema principal Accesos, VPN y Contraseñas (2.936) · Derivaciones 337.

## Columnas extra en Datos
- `TEMA_ANTERIOR`: tema antes de la recategorización.
- `TIPO_CORREO`: tipo de solicitud de correo (solo tickets con correo), por palabras clave.
- `METODO_TEMA`: Original / Modelo por similitud / Palabra clave (parámetros usuario) / Palabra clave complementaria / Derivación a otra área / Sin información suficiente.
