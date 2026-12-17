# Métricas de Tickets y Correos (PBIP)

Proyecto Power BI (.pbip, TMDL + PBIR) que replica el diseño de referencia.

## Abrir
1. Dejar `metricas_tickets_correo.xlsx` en `C:\Users\nmunozm\Documents\Tickets SAP mesa de ayuda\power bi\BASES\` (ruta ya configurada en el parámetro `RutaExcel`).
2. Abrir `TicketsCorreo.pbip` en Power BI Desktop (vista previa PBIR/TMDL habilitada si la versión lo pide).
3. Si el xlsx está en otra ruta: Transformar datos > Administrar parámetros > `RutaExcel`.
4. Cerrar y aplicar / Actualizar.
5. Opcional: Archivo > Guardar como `.pbix`.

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
| Sin tema asignado | `CALCULATE ( COUNTROWS ( Tickets ), Tickets[TEMA] = "Sin tema" ) + 0` |
| Subtitulo | texto dinámico con período y fuente |

## Valores esperados (control)
Total 6.755 · Con correo 340 · 5,0% · Sin tema 1.375.
Por mes: Jun 1.098/53 · Jul 1.258/45 · Ago 1.254/65 · Sep 1.282/64 · Oct 1.196/73 · Nov 667/40.
