import sys; sys.path.insert(0,'/tmp/gen')
import pandas as pd
from recat import recat
from kw import RAW, TEMA as CODTEMA
from kw2 import DERIV_RX, SUPP, DERIV
from tipocorreo import tipo_correo, TIPOS
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.table import Table, TableStyleInfo
SRC, OUT = sys.argv[1], sys.argv[2]
D = pd.read_excel(SRC, sheet_name='Datos')
D = D[D.SOLICITANTE.astype(str).str.strip().str.lower() != 'jfernandezm'].copy()
D['TEMA_ANTERIOR'] = D.TEMA
D['METODO_TEMA'] = D.TEMA_INFERIDO.map({0: 'Original', 1: 'Modelo por similitud'})
D['PALABRA_CLAVE'] = None
idx = D.index[D.TEMA == 'Sin tema']
for i in idx:
    t, m, k = recat(D.at[i, 'DETALLE'])
    if t:
        D.at[i, 'TEMA'] = t; D.at[i, 'METODO_TEMA'] = m; D.at[i, 'PALABRA_CLAVE'] = k
    else:
        D.at[i, 'METODO_TEMA'] = 'Sin información suficiente'
# Override pedido el usuario (18-dic): números de pedido/SOLPED -> código 0003; resto Sin tema -> Derivaciones
LISTA_0003 = ["202605-9005528-32011021-100018856","9300338288","200219296","200219376","167266 Santiago - Santiago","200218481",
 "200220584","168225 Maqsa Riesco","CCBLC / pedido 200220682","200221347","200221748","200221921","200220516","eliminar pedido 9300345711"]
L3 = {x.strip().lower() for x in LISTA_0003}
m3 = (D.TEMA_ANTERIOR == 'Sin tema') & D.DETALLE.fillna('').astype(str).str.strip().str.lower().isin(L3)
D.loc[m3, 'TEMA'] = 'Logística y Despacho SOLPED'; D.loc[m3, 'METODO_TEMA'] = 'Asignación manual usuario (0003)'; D.loc[m3, 'PALABRA_CLAVE'] = None
mr = D.TEMA == 'Sin tema'
D.loc[mr, 'TEMA'] = DERIV; D.loc[mr, 'METODO_TEMA'] = 'Derivación (sin información, decisión usuario)'
print('override 0003:', int(m3.sum()), ' sin tema -> derivación:', int(mr.sum()))
D['TIPO_CORREO'] = [tipo_correo(t) if e == 1 else None for t, e in zip(D.DETALLE, D.ES_CORREO)]
D['FECHA'] = pd.to_datetime(D.FECHA).dt.date
cols = ['SOLICITANTE','ORIGEN','CATEGORIA','TEMA','RESOLUTOR','DETALLE','FECHA','DIAS','ESTADO','ARCHIVO_ORIGEN','MES','ES_CORREO',
        'TEMA_CODIGO_ORIGEN','TEMA_ANTERIOR','METODO_TEMA','PALABRA_CLAVE','TIPO_CORREO']
D = D[cols].reset_index(drop=True)
n = len(D)
g = D.groupby('MES').agg(Tickets=('TEMA','size'), Tickets_sobre_correo=('ES_CORREO','sum'),
                         Derivaciones=('TEMA', lambda s: (s == DERIV).sum())).reset_index()
g = pd.concat([g, pd.DataFrame([{'MES':'Total','Tickets':g.Tickets.sum(),'Tickets_sobre_correo':g.Tickets_sobre_correo.sum(),'Derivaciones':g.Derivaciones.sum()}])])
g['% sobre correo'] = (g.Tickets_sobre_correo / g.Tickets).round(4)
mo = D.groupby('TEMA').agg(Tickets=('TEMA','size'), Tickets_sobre_correo=('ES_CORREO','sum')).sort_values('Tickets', ascending=False).reset_index()
mo['% del total'] = (mo.Tickets / n).round(4)
mx = pd.crosstab(D.TEMA, D.MES, margins=True, margins_name='Total').reset_index()
t10 = D.groupby('SOLICITANTE').ES_CORREO.sum().sort_values(ascending=False, kind='stable').head(10).rename('Tickets_sobre_correo').reset_index()
tu = D.groupby('SOLICITANTE').agg(Tickets_total=('TEMA','size'), Tickets_sobre_correo=('ES_CORREO','sum')).sort_values(['Tickets_sobre_correo','Tickets_total'], ascending=False).head(10).reset_index()
cam = pd.crosstab(D.TEMA_ANTERIOR, D.TEMA).stack().rename('Tickets').reset_index().query('Tickets>0 and TEMA_ANTERIOR=="Sin tema"').sort_values('Tickets', ascending=False)
cam = cam.rename(columns={'TEMA':'TEMA_NUEVO'})
der = D[D.TEMA == DERIV][['FECHA','SOLICITANTE','DETALLE','PALABRA_CLAVE','MES']].sort_values('FECHA')
sint = D[D.TEMA == 'Sin tema'][['FECHA','SOLICITANTE','DETALLE','MES']].sort_values('FECHA')
# catalogue
cat_rows = []
codes_by_tema = {}
for c, t in CODTEMA.items(): codes_by_tema.setdefault(t, []).append(c)
desc = {"Accesos, VPN y Contraseñas": "Claves, contraseñas, VPN/GlobalProtect, ingreso a sistemas y portales, Power BI",
 "Plataformas, Redes y Otros Servicios": "SAP, correo corporativo, firma electrónica, licencias de software, redes, internet, telefonía",
 "Soporte Hardware y Rendimiento": "Notebook/PC, lentitud, periféricos, audio, cámara, disco, RAM, dominio",
 "Logística y Despacho SOLPED": "SOLPED, despacho y coordinación de envío de equipos",
 "Navegadores y Portales Web": "Chrome, navegadores, páginas bloqueadas, portal Salfa",
 "Activación y Errores Office/Windows": "Activación y licencias de Office/Windows, errores de Office",
 "Devolución de Equipos": "Devolución de equipos",
 "Impresoras e Insumos": "Impresoras, tóner, escáner, impresión",
 "Respaldo de Información": "Respaldo y recuperación de archivos",
 "Antivirus y Seguridad": "Antivirus, alertas de seguridad, correos sospechosos",
 "Asistencia Remota": "Soporte remoto, TeamViewer, teletrabajo",
 "Formateo y Masterización": "Formateo y masterización de equipos",
 DERIV: "Solicitudes de otras áreas (contratos, facturas, rendiciones, RR.HH., compras, cotizaciones)",
 "Sin tema": "Detalle sin información suficiente"}
for t in mo.TEMA:
    cat_rows.append({'TEMA': t, 'CODIGOS_ORIGEN': ', '.join(codes_by_tema.get(t, [])), 'DESCRIPCION': desc.get(t, ''),
                     'Tickets': int((D.TEMA == t).sum())})
cat = pd.DataFrame(cat_rows)
kw_rows = [{'ORIGEN_REGLA':'Parámetros usuario','CODIGO':c,'TEMA':CODTEMA[c],'PALABRA':w} for c, ws in RAW for w in ws]
kw_rows += [{'ORIGEN_REGLA':'Derivación (no TI)','CODIGO':'','TEMA':DERIV,'PALABRA':x} for x in DERIV_RX]
kw_rows += [{'ORIGEN_REGLA':'Complementaria','CODIGO':'','TEMA':t,'PALABRA':x} for t, xs in SUPP for x in xs]
kw = pd.DataFrame(kw_rows)
C = D[D.ES_CORREO == 1]
tc = C.groupby('TIPO_CORREO').size().sort_values(ascending=False).rename('Solicitudes').reset_index(); tc['% de solicitudes'] = (tc.Solicitudes / len(C)).round(4)
tct = pd.crosstab(C.TEMA, C.TIPO_CORREO, margins=True, margins_name='Total').reset_index()
tcm = pd.crosstab(C.TIPO_CORREO, C.MES, margins=True, margins_name='Total').reset_index()
kw = pd.concat([kw, pd.DataFrame([{'ORIGEN_REGLA':'Tipo de correo','CODIGO':'','TEMA':t,'PALABRA':x} for t, xs in TIPOS for x in xs])])
sheets = [('Datos', D), ('Catalogo_Temas', cat), ('Tickets_por_mes', g), ('Motivos', mo), ('Motivo_x_mes', mx),
          ('Top10_correo', t10), ('Top10_usuarios_total', tu), ('Tipos_correo', tc), ('Tipo_correo_x_tema', tct), ('Tipo_correo_x_mes', tcm), ('Cambios_Sin_tema', cam), ('Derivaciones', der),
          ('Sin_tema_restante', sint), ('Reglas_Palabras_Clave', kw)]
wb = Workbook(); wb.remove(wb.active)
for name, df in sheets:
    ws = wb.create_sheet(name); ws.append(list(df.columns))
    for r in df.itertuples(index=False):
        ws.append([None if (not isinstance(v, str) and pd.isna(v)) else (int(v) if hasattr(v, 'dtype') and 'int' in str(v.dtype) else v) for v in r])
    for c in ws[1]:
        c.font = Font(bold=True, color='FFFFFF'); c.fill = PatternFill('solid', fgColor='AB0F0F'); c.alignment = Alignment(horizontal='center', vertical='center')
    for i, col in enumerate(df.columns, 1):
        L = df[col].astype(str).str.len()
        ws.column_dimensions[get_column_letter(i)].width = min(60, max(10, len(str(col)) + 2, int(L.quantile(.95)) + 2 if len(df) else 10))
        fmt = '0.0%' if col.startswith('%') else ('dd-mm-yyyy' if col == 'FECHA' else None)
        if fmt:
            for cell in ws.iter_cols(min_col=i, max_col=i, min_row=2): [setattr(x, 'number_format', fmt) for x in cell]
    ws.freeze_panes = 'A2'
    if len(df):
        ws.auto_filter.ref = ws.dimensions
wb.save(OUT)
print(n, 'filas'); print(mo.to_string()); print(g.to_string()); print(t10.head(3).to_string())
print(D.METODO_TEMA.value_counts().to_string())
