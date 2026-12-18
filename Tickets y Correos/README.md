# Métricas de Tickets y Correos (PBIP)

Proyecto Power BI (.pbip, TMDL + PBIR) que replica el diseño de referencia.

## Abrir
1. Dejar `metricas_tickets_correo.xlsx` en `C:\Users\nmunozm\Documents\Tickets SAP mesa de ayuda\power bi\BASES\` (ruta ya configurada en el parámetro `RutaExcel`).
2. Abrir `TicketsCorreo.pbip` en Power BI Desktop (vista previa PBIR/TMDL habilitada si la versión lo pide).
3. Si el xlsx está en otra ruta: Transformar datos > Administrar parámetros > `RutaExcel`.
4. Cerrar y aplicar / Actualizar.
5. Opcional: Archivo > Guardar como `.pbix`.

## Páginas
1. **Métricas**: KPIs (total, % con correo, derivaciones), tickets por mes y % con correo, motivos (TEMA), resumen mensual.
2. **Usuarios y correos**: KPIs de correo (tickets con correo, %, usuario con más correos, usuarios que escriben por correo), Top 10 usuarios, tipo de correo, correos por tema, detalle de tickets con correo y matriz tema → tipo de correo × mes.
El segmentador de Mes está sincronizado entre ambas páginas.

## Modelo
- `Tickets` (hechos): hoja `Datos` del xlsx. TEMA vacío → "Sin tema".
- `Calendario` (dimensión, tabla DAX): mes inicial a fin de mes final de `Tickets[FECHA]`. Relación 1:* `Calendario[Fecha]` → `Tickets[FECHA]`.
- Auto fecha/hora desactivado.

## Medidas (tabla Tickets)
| Medida | DAX |
|---|---|
| Total de tickets | `COUNTROWS ( Tickets )` |
| Tickets con correo | `CALCULATE ( COUNTROWS ( Tickets ), Tickets[ES_CORREO] = 1 ) + 0` |
| Tickets sin correo | `[Total de tickets] - [Tickets con correo]` |
| % con correo | `DIVIDE ( [Tickets con correo], [Total de tickets] )` |
| Derivaciones a otras áreas | `CALCULATE ( COUNTROWS ( Tickets ), Tickets[TEMA] = "Derivaciones a otras áreas" ) + 0` |
| Sin tema asignado | `CALCULATE ( COUNTROWS ( Tickets ), Tickets[TEMA] = "Sin tema" ) + 0` |
| Subtitulo | texto dinámico con período y fuente |

## Valores esperados (control, base sin jfernandezm)
Total 7.705 · Con correo 385 · 5,0% · Derivaciones a otras áreas 270 · Sin tema 100.

## Columnas extra en Datos
- `TEMA_ANTERIOR`: tema antes de la recategorización.
- `TIPO_CORREO`: tipo de solicitud de correo (solo tickets con correo), por palabras clave.
- `METODO_TEMA`: Original / Modelo por similitud / Palabra clave (parámetros usuario) / Palabra clave complementaria / Derivación a otra área / Sin información suficiente.
