import json, os, shutil, uuid, sys

OUT = sys.argv[1]
THEME_SRC = sys.argv[2]  # Fluent2 base theme json from original pbix
NAME = "TicketsCorreo"
RED, BLUE, GRAY_BG, GRAY_BAR = "#AB0F0F", "#1F4E79", "#F2F2F2", "#D9D9D9"

def gid(seed):
    return str(uuid.uuid5(uuid.NAMESPACE_URL, "tickets-correo/" + seed))

def hid(seed):
    return gid(seed).replace("-", "")[:20]

def w(path, content):
    p = os.path.join(OUT, path)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    if not isinstance(content, str):
        content = json.dumps(content, ensure_ascii=False, indent=2)
    with open(p, "w", encoding="utf-8", newline="\n") as f:
        f.write(content)

if os.path.exists(OUT):
    shutil.rmtree(OUT)

# ---------------- PBIP shell ----------------
w(f"{NAME}.pbip", {
    "$schema": "https://developer.microsoft.com/json-schemas/fabric/pbip/pbipProperties/1.0.0/schema.json",
    "version": "1.0",
    "artifacts": [{"report": {"path": f"{NAME}.Report"}}],
    "settings": {"enableAutoRecovery": True}})
w(".gitignore", "**/.pbi/localSettings.json\n**/.pbi/cache.abf\n")

def platform(kind):
    return {"$schema": "https://developer.microsoft.com/json-schemas/fabric/gitIntegration/platformProperties/2.0.0/schema.json",
            "metadata": {"type": kind, "displayName": NAME},
            "config": {"version": "2.0", "logicalId": gid("logical/" + kind)}}

# ---------------- Semantic model (TMDL) ----------------
SM = f"{NAME}.SemanticModel"
w(f"{SM}/.platform", platform("SemanticModel"))
w(f"{SM}/definition.pbism", {
    "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/semanticModel/definitionProperties/1.0.0/schema.json",
    "version": "4.2", "settings": {}})

w(f"{SM}/definition/database.tmdl", "database\n\tcompatibilityLevel: 1600\n")
w(f"{SM}/definition/model.tmdl", f"""model Model
\tculture: es-ES
\tdefaultPowerBIDataSourceVersion: powerBI_V3
\tsourceQueryCulture: es-CL
\tdataAccessOptions
\t\tlegacyRedirects
\t\treturnErrorValuesAsNull

annotation __PBI_TimeIntelligenceEnabled = 0

annotation PBI_QueryOrder = ["RutaExcel","Tickets"]

ref table Tickets
ref table Calendario
""")

w(f"{SM}/definition/expressions.tmdl", f"""expression RutaExcel = "C:\\Users\\nmunozm\\Documents\\Tickets SAP mesa de ayuda\\power bi\\BASES\\metricas_tickets_correo.xlsx" meta [IsParameterQuery=true, Type="Text", IsParameterQueryRequired=true]
\tlineageTag: {gid('expr/RutaExcel')}

\tannotation PBI_ResultType = Text

\tannotation PBI_NavigationStepName = Navegación
""")

def col(table, name, dtype, fmt=None, summarize="none", extra=""):
    s = f"\tcolumn {name}\n\t\tdataType: {dtype}\n"
    if fmt:
        s += f"\t\tformatString: {fmt}\n"
    s += f"\t\tlineageTag: {gid(f'col/{table}/{name}')}\n\t\tsummarizeBy: {summarize}\n\t\tsourceColumn: {name}\n"
    s += extra
    s += "\n\t\tannotation SummarizationSetBy = Automatic\n\n"
    return s

def meas(name, expr, fmt, folder="Métricas"):
    qn = f"'{name}'" if any(c in name for c in " %") else name
    return (f"\tmeasure {qn} = {expr}\n\t\tformatString: {fmt}\n\t\tdisplayFolder: {folder}\n"
            f"\t\tlineageTag: {gid('measure/' + name)}\n\n")

M_TOTAL, M_CORREO, M_SIN, M_PCT, M_SINTEMA, M_SUB = (
    "Total de tickets", "Tickets con correo", "Tickets sin correo", "% con correo",
    "Sin tema asignado", "Subtitulo")
M_TOPU = "Usuario con más correos"
M_DERIV = "Derivaciones a otras áreas"

tickets = f"table Tickets\n\tlineageTag: {gid('table/Tickets')}\n\n"
tickets += meas(M_TOTAL, "COUNTROWS ( Tickets )", "#,0")
tickets += meas(M_CORREO, "CALCULATE ( COUNTROWS ( Tickets ), Tickets[ES_CORREO] = 1 ) + 0", "#,0")
tickets += meas(M_SIN, f"[{M_TOTAL}] - [{M_CORREO}]", "#,0")
tickets += meas(M_PCT, f"DIVIDE ( [{M_CORREO}], [{M_TOTAL}] )", "0.0%")
tickets += meas(M_TOPU,
    "\n\t\t\tVAR _t = TOPN ( 1, FILTER ( ADDCOLUMNS ( VALUES ( Tickets[SOLICITANTE] ), \"@c\", [Tickets con correo] ), [@c] > 0 ), [@c], DESC, Tickets[SOLICITANTE], ASC )"
    "\n\t\t\tRETURN IF ( ISEMPTY ( _t ), \"—\", MAXX ( _t, Tickets[SOLICITANTE] ) & \" (\" & MAXX ( _t, [@c] ) & \")\" )",
    "", folder="Textos").replace("\t\tformatString: \n", "")
tickets += meas(M_DERIV, "CALCULATE ( COUNTROWS ( Tickets ), Tickets[TEMA] = \"Derivaciones a otras áreas\" ) + 0", "#,0")
tickets += meas(M_SINTEMA, f"CALCULATE ( COUNTROWS ( Tickets ), Tickets[TEMA] = \"Sin tema\" ) + 0", "#,0")
tickets += meas(M_SUB,
    "\n\t\t\t\"Período: \" & FORMAT ( MIN ( Tickets[FECHA] ), \"mmm\", \"es-ES\" ) & \" – \" & FORMAT ( MAX ( Tickets[FECHA] ), \"d mmm yyyy\", \"es-ES\" )"
    "\n\t\t\t\t& \"  ·  Fuente: metricas_tickets_correo.xlsx  ·  \"\"Correo\"\" = DETALLE contiene \"\"correo\"\"\"",
    "", folder="Textos").replace("\t\tformatString: \n", "")
for name, dt, fmt, summ in [
        ("SOLICITANTE", "string", None, "none"), ("ORIGEN", "int64", "0", "none"),
        ("CATEGORIA", "int64", "0", "none"), ("TEMA", "string", None, "none"),
        ("RESOLUTOR", "string", None, "none"), ("DETALLE", "string", None, "none"),
        ("FECHA", "dateTime", "Short Date", "none"), ("DIAS", "int64", "0", "sum"),
        ("ESTADO", "string", None, "none"), ("MES", "string", None, "none"),
        ("ES_CORREO", "int64", "0", "sum"),
        ("TEMA_ANTERIOR", "string", None, "none"), ("METODO_TEMA", "string", None, "none")]:
    tickets += col("Tickets", name, dt, fmt, summ)
tickets += """\tpartition Tickets = m
\t\tmode: import
\t\tsource =
\t\t\t\tlet
\t\t\t\t    Origen = Excel.Workbook(File.Contents(RutaExcel), null, true),
\t\t\t\t    Datos_Sheet = Origen{[Item="Datos",Kind="Sheet"]}[Data],
\t\t\t\t    Encabezados = Table.PromoteHeaders(Datos_Sheet, [PromoteAllScalars=true]),
\t\t\t\t    Columnas = Table.SelectColumns(Encabezados, {"SOLICITANTE", "ORIGEN", "CATEGORIA", "TEMA", "RESOLUTOR", "DETALLE", "FECHA", "DIAS", "ESTADO", "MES", "ES_CORREO", "TEMA_ANTERIOR", "METODO_TEMA"}, MissingField.UseNull),
\t\t\t\t    Tipos = Table.TransformColumnTypes(Columnas, {{"SOLICITANTE", type text}, {"ORIGEN", Int64.Type}, {"CATEGORIA", Int64.Type}, {"TEMA", type text}, {"RESOLUTOR", type text}, {"DETALLE", type text}, {"FECHA", type date}, {"DIAS", Int64.Type}, {"ESTADO", type text}, {"MES", type text}, {"ES_CORREO", Int64.Type}, {"TEMA_ANTERIOR", type text}, {"METODO_TEMA", type text}}),
\t\t\t\t    TemaVacio = Table.ReplaceValue(Tipos, each [TEMA], each if [TEMA] = null or Text.Trim([TEMA]) = "" then "Sin tema" else [TEMA], Replacer.ReplaceValue, {"TEMA"})
\t\t\t\tin
\t\t\t\t    TemaVacio

\tannotation PBI_ResultType = Table
"""
w(f"{SM}/definition/tables/Tickets.tmdl", tickets)

def ccol(name, dtype, fmt=None, extra=""):
    s = f"\tcolumn {name}\n\t\tdataType: {dtype}\n"
    if fmt:
        s += f"\t\tformatString: {fmt}\n"
    s += (f"\t\tlineageTag: {gid('col/Calendario/' + name)}\n\t\tsummarizeBy: none\n"
          f"\t\tisNameInferred\n\t\tsourceColumn: [{name}]\n{extra}\n\t\tannotation SummarizationSetBy = Automatic\n\n")
    return s

cal = f"table Calendario\n\tlineageTag: {gid('table/Calendario')}\n\tdataCategory: Time\n\n"
cal += ccol("Fecha", "dateTime", "Short Date", "\t\tisKey\n")
cal += ccol("Anio", "int64", "0")
cal += ccol("MesNum", "int64", "0")
cal += ccol("AnioMes", "int64", "0")
cal += ccol("Mes", "string", None, "\t\tsortByColumn: AnioMes\n")
cal += ccol("MesCorto", "string", None, "\t\tsortByColumn: AnioMes\n")
cal += """\tpartition Calendario = calculated
\t\tmode: import
\t\tsource = ```
\t\t\t\tVAR _ini = DATE ( YEAR ( MIN ( Tickets[FECHA] ) ), MONTH ( MIN ( Tickets[FECHA] ) ), 1 )
\t\t\t\tVAR _fin = EOMONTH ( MAX ( Tickets[FECHA] ), 0 )
\t\t\t\tRETURN
\t\t\t\t    ADDCOLUMNS (
\t\t\t\t        SELECTCOLUMNS ( CALENDAR ( _ini, _fin ), "Fecha", [Date] ),
\t\t\t\t        "Anio", YEAR ( [Fecha] ),
\t\t\t\t        "MesNum", MONTH ( [Fecha] ),
\t\t\t\t        "AnioMes", YEAR ( [Fecha] ) * 100 + MONTH ( [Fecha] ),
\t\t\t\t        "Mes", UPPER ( LEFT ( FORMAT ( [Fecha], "mmm", "es-ES" ), 1 ) ) & MID ( FORMAT ( [Fecha], "mmm", "es-ES" ), 2, 3 ) & " " & YEAR ( [Fecha] ),
\t\t\t\t        "MesCorto", UPPER ( LEFT ( FORMAT ( [Fecha], "mmm", "es-ES" ), 1 ) ) & MID ( FORMAT ( [Fecha], "mmm", "es-ES" ), 2, 3 )
\t\t\t\t    )
\t\t\t\t```

\tannotation PBI_Id = """ + hid("calpbiid") + "\n"
w(f"{SM}/definition/tables/Calendario.tmdl", cal)

w(f"{SM}/definition/relationships.tmdl", f"""relationship {gid('rel/fecha')}
\tfromColumn: Tickets.FECHA
\ttoColumn: Calendario.Fecha
""")

# ---------------- Report (PBIR) ----------------
RP = f"{NAME}.Report"
w(f"{RP}/.platform", platform("Report"))
w(f"{RP}/definition.pbir", {
    "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definitionProperties/2.0.0/schema.json",
    "version": "4.0",
    "datasetReference": {"byPath": {"path": f"../{SM}"}}})
theme_name = "Fluent2-CY26SU10"
os.makedirs(os.path.join(OUT, RP, "StaticResources/SharedResources/BaseThemes"), exist_ok=True)
shutil.copy(THEME_SRC, os.path.join(OUT, RP, f"StaticResources/SharedResources/BaseThemes/{theme_name}.json"))
D = f"{RP}/definition"
w(f"{D}/version.json", {"$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/versionMetadata/1.0.0/schema.json", "version": "2.0.0"})
w(f"{D}/report.json", {
    "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/report/3.3.0/schema.json",
    "themeCollection": {"baseTheme": {"name": theme_name, "reportVersionAtImport": {"visual": "2.14.0", "report": "3.4.0", "page": "2.3.1"}, "type": "SharedResources"}},
    "objects": {"outspacePane": [{"properties": {"expanded": {"expr": {"Literal": {"Value": "false"}}}}}]},
    "resourcePackages": [{"name": "SharedResources", "type": "SharedResources",
                          "items": [{"name": theme_name, "path": f"BaseThemes/{theme_name}.json", "type": "BaseTheme"}]}],
    "settings": {"useStylableVisualContainerHeader": True, "exportDataMode": "AllowSummarized",
                 "defaultDrillFilterOtherVisuals": True, "allowChangeFilterTypes": True,
                 "useEnhancedTooltips": True, "useDefaultAggregateDisplayName": True}})
PAGE = hid("page/main")
w(f"{D}/pages/pages.json", {"$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/pagesMetadata/1.0.0/schema.json",
                            "pageOrder": [PAGE], "activePageName": PAGE})
w(f"{D}/pages/{PAGE}/page.json", {
    "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/page/2.0.0/schema.json",
    "name": PAGE, "displayName": "Tickets y Correos", "displayOption": "FitToPage", "height": 1080, "width": 1920,
    "objects": {"background": [{"properties": {"color": {"solid": {"color": {"expr": {"Literal": {"Value": "'#FFFFFF'"}}}}},
                                               "transparency": {"expr": {"Literal": {"Value": "0D"}}}}}]}})

# --- helpers ---
def L(v):
    if isinstance(v, bool):
        s = "true" if v else "false"
    elif isinstance(v, (int, float)):
        s = f"{v}D"
    else:
        s = f"'{v}'"
    return {"expr": {"Literal": {"Value": s}}}

def color(c):
    return {"solid": {"color": L(c)}}

def props(**kw):
    return [{"properties": kw}]

def measure(name, ent="Tickets"):
    return {"Measure": {"Expression": {"SourceRef": {"Entity": ent}}, "Property": name}}

def column(name, ent):
    return {"Column": {"Expression": {"SourceRef": {"Entity": ent}}, "Property": name}}

def proj_m(name, display=None):
    p = {"field": measure(name), "queryRef": f"Tickets.{name}", "nativeQueryRef": name}
    if display:
        p["displayName"] = display
    return p

def proj_c(name, ent, active=True):
    p = {"field": column(name, ent), "queryRef": f"{ent}.{name}", "nativeQueryRef": name}
    if active:
        p["active"] = True
    return p

def title(text, size=16):
    return {"title": props(show=L(True), text=L(text), fontSize=L(size), bold=L(True),
                           alignment=L("left"), fontColor=color("#000000")),
            "subTitle": props(show=L(False)),
            "background": props(show=L(False)),
            "border": props(show=L(False)),
            "dropShadow": props(show=L(False))}

def visual(vid, x, y, wd, ht, z, vis, filters=None):
    v = {"$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/visualContainer/2.4.0/schema.json",
         "name": vid,
         "position": {"x": x, "y": y, "z": z, "height": ht, "width": wd, "tabOrder": z},
         "visual": vis}
    if filters:
        v["filterConfig"] = {"filters": filters}
    w(f"{D}/pages/{PAGE}/visuals/{vid}/visual.json", v)

def topn(fid, col_name, ent, meas_name, n=10):
    return {"name": fid, "field": column(col_name, ent), "type": "TopN",
            "filter": {"Version": 2,
                       "From": [{"Name": "subquery", "Type": 2, "Expression": {"Subquery": {"Query": {
                           "Version": 2,
                           "From": [{"Name": "t", "Entity": ent, "Type": 0}],
                           "Select": [{"Column": {"Expression": {"SourceRef": {"Source": "t"}}, "Property": col_name}, "Name": "field"}],
                           "OrderBy": [{"Direction": 2, "Expression": {"Measure": {"Expression": {"SourceRef": {"Source": "t"}}, "Property": meas_name}}}],
                           "Top": n}}}},
                                {"Name": "t", "Entity": ent, "Type": 0}],
                       "Where": [{"Condition": {"In": {
                           "Expressions": [{"Column": {"Expression": {"SourceRef": {"Source": "t"}}, "Property": col_name}}],
                           "Table": {"SourceRef": {"Source": "subquery"}}}}}]}}

def sel(qref):
    return {"metadata": qref}

z = 0
def nz():
    global z
    z += 1000
    return z

# 1. Title textbox
visual(hid("v/title"), 30, 8, 1100, 56, nz(), {
    "visualType": "textbox",
    "objects": {"general": [{"properties": {"paragraphs": [{"textRuns": [
        {"value": "Métricas de Tickets y Correos",
         "textStyle": {"fontWeight": "bold", "fontSize": "28pt", "color": "#000000"}}]}]}}]},
    "visualContainerObjects": {"background": props(show=L(False)), "border": props(show=L(False))},
    "drillFilterOtherVisuals": True})

# 2. Dynamic subtitle (card, left)
visual(hid("v/subtitle"), 30, 58, 1100, 34, nz(), {
    "visualType": "card",
    "query": {"queryState": {"Values": {"projections": [proj_m(M_SUB)]}}},
    "objects": {"labels": props(color=color("#808080"), fontSize=L(12), fontFamily=L("Segoe UI")),
                "categoryLabels": props(show=L(False))},
    "visualContainerObjects": {"background": props(show=L(False)), "border": props(show=L(False)),
                               "title": props(show=L(False)), "dropShadow": props(show=L(False)),
                               "padding": props(top=L(0), bottom=L(0), left=L(0), right=L(0))},
    "drillFilterOtherVisuals": True})

# 3. KPI cards
kpis = [(M_TOTAL, "Total de tickets"), (M_TOPU, "Usuario con más correos"),
        (M_PCT, "% con correo"), (M_DERIV, "Derivaciones a otras áreas")]
for i, (m, label) in enumerate(kpis):
    visual(hid("v/kpi/" + m), 38 + i * 470.67, 100, 432, 130, nz(), {
        "visualType": "card",
        "query": {"queryState": {"Values": {"projections": [proj_m(m, label)]}}},
        "objects": {"labels": props(color=color(RED), fontSize=L(28 if m == M_TOPU else 40), bold=L(True), labelDisplayUnits=L(1), labelPrecision=L(1 if m == M_PCT else 0)),
                    "categoryLabels": props(show=L(True), color=color("#404040"), fontSize=L(14))},
        "visualContainerObjects": {"background": props(show=L(True), color=color(GRAY_BG), transparency=L(0)),
                                   "border": props(show=L(False)), "title": props(show=L(False)),
                                   "dropShadow": props(show=L(False))},
        "drillFilterOtherVisuals": True})

# 3b. Month slicer
visual(hid("v/slicer/mes"), 1490, 14, 400, 76, nz(), {
    "visualType": "slicer",
    "query": {"queryState": {"Values": {"projections": [proj_c("Mes", "Calendario")]}},
              "sortDefinition": {"sort": [{"field": column("Mes", "Calendario"), "direction": "Ascending"}], "isDefaultSort": True}},
    "objects": {"data": props(mode=L("Dropdown")),
                "header": props(show=L(True), text=L("Mes"), fontColor=color("#404040"), textSize=L(11)),
                "items": props(textSize=L(12)),
                "selection": props(selectAllCheckboxEnabled=L(True), singleSelect=L(False))},
    "visualContainerObjects": {"background": props(show=L(False)), "border": props(show=L(False)),
                               "title": props(show=L(False)), "dropShadow": props(show=L(False))},
    "drillFilterOtherVisuals": True})

# 4. Combo: tickets por mes + % correo
q_corr, q_sin, q_pct = f"Tickets.{M_CORREO}", f"Tickets.{M_SIN}", f"Tickets.{M_PCT}"
visual(hid("v/combo"), 30, 255, 1090, 450, nz(), {
    "visualType": "lineStackedColumnComboChart",
    "query": {"queryState": {
        "Category": {"projections": [proj_c("Mes", "Calendario")]},
        "Y": {"projections": [proj_m(M_CORREO, "Con correo"), proj_m(M_SIN, "Sin correo")]},
        "Y2": {"projections": [proj_m(M_PCT, "% correo")]}},
        "sortDefinition": {"sort": [{"field": column("Mes", "Calendario"), "direction": "Ascending"}], "isDefaultSort": True}},
    "objects": {
        "dataPoint": [{"properties": {"fill": color(RED)}, "selector": sel(q_corr)},
                      {"properties": {"fill": color(GRAY_BAR)}, "selector": sel(q_sin)},
                      {"properties": {"fill": color(BLUE)}, "selector": sel(q_pct)}],
        "labels": [{"properties": {"show": L(True), "color": color(BLUE), "fontSize": L(11), "bold": L(True)}},
                   {"properties": {"showSeries": L(False)}, "selector": sel(q_corr)},
                   {"properties": {"showSeries": L(False)}, "selector": sel(q_sin)},
                   {"properties": {"showSeries": L(True), "labelPrecision": L(1)}, "selector": sel(q_pct)}],
        "totals": props(show=L(True), fontSize=L(11), color=color("#000000")),
        "lineStyles": props(strokeWidth=L(3), showMarker=L(True), markerSize=L(6)),
        "legend": props(show=L(True), position=L("BottomCenter"), showTitle=L(False)),
        "categoryAxis": props(show=L(True), showAxisTitle=L(False)),
        "valueAxis": props(show=L(True), showAxisTitle=L(False), secShow=L(False), gridlineShow=L(False))},
    "visualContainerObjects": title("Tickets por mes y % con correo"),
    "drillFilterOtherVisuals": True})

# 5. Motivos (TEMA)
visual(hid("v/tema"), 1140, 255, 750, 450, nz(), {
    "visualType": "clusteredBarChart",
    "query": {"queryState": {
        "Category": {"projections": [proj_c("TEMA", "Tickets")]},
        "Y": {"projections": [proj_m(M_TOTAL, "Tickets")]}},
        "sortDefinition": {"sort": [{"field": measure(M_TOTAL), "direction": "Descending"}], "isDefaultSort": True}},
    "objects": {"dataPoint": props(fill=color(RED)),
                "labels": props(show=L(True), color=color("#000000"), fontSize=L(10), labelDisplayUnits=L(1)),
                "categoryAxis": props(show=L(True), showAxisTitle=L(False), maxMarginFactor=L(45)),
                "valueAxis": props(show=L(True), showAxisTitle=L(False), gridlineShow=L(False))},
    "visualContainerObjects": title("Motivos de los tickets (TEMA)"),
    "drillFilterOtherVisuals": True},
    filters=[topn(hid("f/tema"), "TEMA", "Tickets", M_TOTAL)])

# 6. Top 10 usuarios por correo
visual(hid("v/users"), 30, 720, 1090, 350, nz(), {
    "visualType": "clusteredBarChart",
    "query": {"queryState": {
        "Category": {"projections": [proj_c("SOLICITANTE", "Tickets")]},
        "Y": {"projections": [proj_m(M_CORREO, "Tickets con correo")]}},
        "sortDefinition": {"sort": [{"field": measure(M_CORREO), "direction": "Descending"}], "isDefaultSort": True}},
    "objects": {"dataPoint": props(fill=color(BLUE)),
                "labels": props(show=L(True), color=color("#000000"), fontSize=L(10)),
                "categoryAxis": props(show=L(True), showAxisTitle=L(False)),
                "valueAxis": props(show=L(True), showAxisTitle=L(False), gridlineShow=L(False))},
    "visualContainerObjects": title("Usuarios con más correos (Top 10)"),
    "drillFilterOtherVisuals": True},
    filters=[topn(hid("f/users"), "SOLICITANTE", "Tickets", M_CORREO)])

# 7. Resumen mensual
visual(hid("v/table"), 1140, 720, 750, 350, nz(), {
    "visualType": "tableEx",
    "query": {"queryState": {"Values": {"projections": [
        proj_c("MesCorto", "Calendario", active=False) | {"displayName": "Mes"},
        proj_m(M_TOTAL, "Tickets"), proj_m(M_CORREO, "Con correo"), proj_m(M_PCT, "% correo")]}},
        "sortDefinition": {"sort": [{"field": column("MesCorto", "Calendario"), "direction": "Ascending"}], "isDefaultSort": True}},
    "objects": {
        "columnHeaders": props(backColor=color(RED), fontColor=color("#FFFFFF"), bold=L(True),
                               alignment=L("Center"), fontSize=L(12), autoSizeColumnWidth=L(False)),
        "values": props(fontSize=L(12), fontColorPrimary=color("#000000"), backColorPrimary=color("#FFFFFF"),
                        backColorSecondary=color("#FFFFFF")),
        "columnFormatting": [{"properties": {"alignment": L("Center")}, "selector": sel(q)} for q in
                             ["Calendario.MesCorto", f"Tickets.{M_TOTAL}", q_corr, q_pct]],
        "columnWidth": [{"properties": {"value": L(170)}, "selector": sel(q)} for q in
                        ["Calendario.MesCorto", f"Tickets.{M_TOTAL}", q_corr, q_pct]],
        "grid": props(gridVertical=L(True), gridHorizontal=L(True), gridVerticalColor=color("#D9D9D9"),
                      gridHorizontalColor=color("#D9D9D9"), rowPadding=L(6)),
        "total": props(totals=L(False))},
    "visualContainerObjects": title("Resumen mensual"),
    "drillFilterOtherVisuals": True})

print("ok", OUT)
