# Métricas de Tickets y Correos (PBIP)

Proyecto Power BI (.pbip, TMDL + PBIR) que replica el diseño de referencia.

## Abrir
1. Dejar `metricas_tickets_correo.xlsx` en `C:\Users\nmunozm\Documents\Tickets SAP mesa de ayuda\power bi\BASES\` (ruta ya configurada en el parámetro `RutaExcel`).
2. Abrir `TicketsCorreo.pbip` en Power BI Desktop (vista previa PBIR/TMDL habilitada si la versión lo pide).
3. Si el xlsx está en otra ruta: Transformar datos > Administrar parámetros > `RutaExcel`.
4. Cerrar y aplicar / Actualizar.
5. Opcional: Archivo > Guardar como `.pbix`.

## Páginas
1. **Métricas**: KPIs (total, % sobre correo, derivaciones), tickets por mes y % sobre correo, motivos (TEMA), resumen mensual.
2. **Usuarios y solicitudes de correo**: KPIs de correo (tickets con correo, %, usuario con más correos, usuarios con solicitudes de correo), Top 10 usuarios, tipo de correo, correos por tema, detalle de tickets con correo y matriz tema → tipo de correo × mes.
El segmentador de Mes está sincronizado entre ambas páginas.

## Modelo
- `Tickets` (hechos): hoja `Datos` del xlsx. TEMA vacío → "Sin tema".
- `Calendario` (dimensión, tabla DAX): mes inicial a fin de mes final de `Tickets[FECHA]`. Relación 1:* `Calendario[Fecha]` → `Tickets[FECHA]`.
- Auto fecha/hora desactivado.

## Definición
Todos los tickets llegan por correo. "Sobre correo" = tickets cuyo asunto es el propio correo electrónico (DETALLE menciona "correo": claves, habilitación, bloqueos, casillas…). "Otros temas" = el resto.

## Medidas (tabla Tickets)
| Medida | DAX |
|---|---|
| Total de tickets | `COUNTROWS ( Tickets )` |
| Tickets sobre correo | `CALCULATE ( COUNTROWS ( Tickets ), Tickets[ES_CORREO] = 1 ) + 0` |
| Tickets otros temas | `[Total de tickets] - [Tickets sobre correo]` |
| % sobre correo | `DIVIDE ( [Tickets sobre correo], [Total de tickets] )` |
| Derivaciones a otras áreas | `CALCULATE ( COUNTROWS ( Tickets ), Tickets[TEMA] = "Derivaciones a otras áreas" ) + 0` |
| Sin tema asignado | `CALCULATE ( COUNTROWS ( Tickets ), Tickets[TEMA] = "Sin tema" ) + 0` |
| Subtitulo | texto dinámico con período y fuente |

## Valores esperados (control, base sin jfernandezm)
Total 7.705 · Sobre correo 385 · 5,0% · Derivaciones a otras áreas 270 · Sin tema 100.

## Columnas extra en Datos
- `TEMA_ANTERIOR`: tema antes de la recategorización.
- `TIPO_CORREO`: tipo de solicitud de correo (solo tickets con correo), por palabras clave.
- `METODO_TEMA`: Original / Modelo por similitud / Palabra clave (parámetros usuario) / Palabra clave complementaria / Derivación a otra área / Sin información suficiente.
