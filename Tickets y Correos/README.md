# Métricas de Tickets (PBIP)

Proyecto Power BI (.pbip, TMDL + PBIR) que replica el diseño de referencia.

## Abrir
1. Dejar el Excel en `C:\Users\nmunozm\Documents\Tickets SAP mesa de ayuda\power bi\BASES\`. El nombre solo debe empezar con `metricas_tickets_correo` (sirve `(3)`, `(3) (1)`, etc.); si hay varios, se usa el modificado más recientemente.
2. Abrir `TicketsCorreo.pbip` en Power BI Desktop y Actualizar.
3. Si la carpeta cambia: Transformar datos > Administrar parámetros > `CarpetaBases`.

## Páginas
1. **Resumen**: tickets recibidos, promedio mensual, tema principal, derivaciones; correos por mes; correos por tema; matriz tema × mes con cantidad y % del mes.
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
- Tickets recibidos = `COUNTROWS ( Tickets )`
- % del mes = `DIVIDE ( [Tickets recibidos], CALCULATE ( [Tickets recibidos], REMOVEFILTERS ( Tickets[TEMA] ) ) )`
- % del total, Promedio mensual, Tema principal, Usuario que más escribe, Usuarios que escriben, Tickets por usuario, Días promedio de atención, Derivaciones a otras áreas.

## Valores de control
Tickets 7.705 · Promedio mensual 1.101 · Tema principal Accesos, VPN y Contraseñas (2.936) · Derivaciones 337.

## Columnas extra en Datos
- `TEMA_ANTERIOR`: tema antes de la recategorización.
- `TIPO_CORREO`: tipo de solicitud de correo (solo tickets con correo), por palabras clave.
- `DIA_SEMANA`, `TIPO_DIA` (Hábil / Fin de semana / Feriado), `FERIADO` (nombre), `ES_HABIL` (1/0). Feriados Chile 2026. Hoja aparte `Dias_no_habiles`.
- `METODO_TEMA`: Original / Modelo por similitud / Palabra clave (parámetros usuario) / Palabra clave complementaria / Derivación a otra área / Sin información suficiente.
