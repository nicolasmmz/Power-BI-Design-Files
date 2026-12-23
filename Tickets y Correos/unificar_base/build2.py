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
FERIADOS = {"2026-06-21": "Día Nacional de los Pueblos Indígenas", "2026-06-29": "San Pedro y San Pablo",
 "2026-07-16": "Virgen del Carmen", "2026-08-15": "Asunción de la Virgen", "2026-09-18": "Independencia Nacional",
 "2026-09-19": "Glorias del Ejército", "2026-10-12": "Encuentro de Dos Mundos", "2026-10-31": "Iglesias Evangélicas y Protestantes",
 "2026-11-01": "Todos los Santos", "2026-12-08": "Inmaculada Concepción", "2026-12-25": "Navidad"}
DIAS_ES = ['Lunes','Martes','Miércoles','Jueves','Viernes','Sábado','Domingo']
_f = pd.to_datetime(D.FECHA)
D['DIA_SEMANA'] = _f.dt.dayofweek.map(lambda i: DIAS_ES[i])
_k = _f.dt.strftime('%Y-%m-%d')
D['FERIADO'] = _k.map(FERIADOS)
D['TIPO_DIA'] = 'Hábil'
D.loc[_f.dt.dayofweek >= 5, 'TIPO_DIA'] = 'Fin de semana'
D.loc[D.FERIADO.notna(), 'TIPO_DIA'] = 'Feriado'
D['ES_HABIL'] = (D.TIPO_DIA == 'Hábil').astype(int)
D['FECHA'] = pd.to_datetime(D.FECHA).dt.date
cols = ['SOLICITANTE','ORIGEN','CATEGORIA','TEMA','RESOLUTOR','DETALLE','FECHA','DIAS','ESTADO','ARCHIVO_ORIGEN','MES','ES_CORREO',
        'TEMA_CODIGO_ORIGEN','TEMA_ANTERIOR','METODO_TEMA','PALABRA_CLAVE','TIPO_CORREO','DIA_SEMANA','TIPO_DIA','FERIADO','ES_HABIL']
D = D[cols].reset_index(drop=True)
n = len(D)
g = D.groupby('MES').agg(Correos=('TEMA','size'), Derivaciones=('TEMA', lambda s: (s == DERIV).sum()), Usuarios=('SOLICITANTE','nunique')).reset_index()
g = pd.concat([g, pd.DataFrame([{'MES':'Total','Correos':g.Correos.sum(),'Derivaciones':g.Derivaciones.sum(),'Usuarios':D.SOLICITANTE.nunique()}])])
mo = D.groupby('TEMA').agg(Correos=('TEMA','size'), Usuarios=('SOLICITANTE','nunique')).sort_values('Correos', ascending=False).reset_index()
mo['% del total'] = (mo.Correos / n).round(4)
mx = pd.crosstab(D.TEMA, D.MES, margins=True, margins_name='Total').reset_index()
mxp = pd.crosstab(D.TEMA, D.MES, normalize='columns').round(4); mxp['Total'] = (D.TEMA.value_counts(normalize=True)).round(4); mxp = mxp.reset_index()
mxp.columns = ['TEMA'] + ['% ' + str(c) for c in mxp.columns[1:]]
tu = D.groupby('SOLICITANTE').agg(Correos=('TEMA','size'), Temas_distintos=('TEMA','nunique'),
       Tema_mas_frecuente=('TEMA', lambda s: s.value_counts().index[0])).sort_values('Correos', ascending=False).head(50).reset_index()
ut = D.groupby(['SOLICITANTE','TEMA']).size().rename('Correos').reset_index().sort_values(['SOLICITANTE','Correos'], ascending=[True, False])
ut['Total_usuario'] = ut.groupby('SOLICITANTE').Correos.transform('sum'); ut = ut.sort_values(['Total_usuario','SOLICITANTE','Correos'], ascending=[False, True, False]).drop(columns='Total_usuario')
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
kw = pd.concat([kw, pd.DataFrame([{'ORIGEN_REGLA':'Tipo de correo','CODIGO':'','TEMA':t,'PALABRA':x} for t, xs in TIPOS for x in xs])])
NH = D[D.ES_HABIL == 0][['FECHA','DIA_SEMANA','TIPO_DIA','FERIADO','SOLICITANTE','TEMA','DETALLE','DIAS','MES']].sort_values('FECHA', kind='stable').reset_index(drop=True)
_nf = pd.to_datetime(NH.FECHA)
NH.insert(0, 'N', range(1, len(NH) + 1))
NH['DIAS_DESDE_TICKET_ANTERIOR'] = _nf.diff().dt.days
def _next_habil(d):
    d = d + pd.Timedelta(days=1)
    while d.dayofweek >= 5 or d.strftime('%Y-%m-%d') in FERIADOS:
        d += pd.Timedelta(days=1)
    return d
_nh = _nf.map(_next_habil)
NH['SIGUIENTE_DIA_HABIL'] = _nh.dt.date
NH['DIAS_HASTA_DIA_HABIL'] = (_nh - _nf).dt.days
NH = NH.rename(columns={'DIAS': 'DIAS_REGISTRADOS'})
rd = pd.crosstab(D.MES, D.TIPO_DIA); rd = rd.reindex(columns=['Hábil','Fin de semana','Feriado'], fill_value=0)
rd['Total'] = rd.sum(axis=1); rd['% no hábil'] = ((rd['Fin de semana'] + rd['Feriado']) / rd.Total).round(4)
rd.loc['Total'] = [rd['Hábil'].sum(), rd['Fin de semana'].sum(), rd['Feriado'].sum(), rd.Total.sum(), round((rd['Fin de semana'].sum()+rd['Feriado'].sum())/rd.Total.sum(),4)]
rd = rd.reset_index()
_cal = pd.DataFrame({'FECHA': pd.date_range('2026-06-01', '2026-12-31', freq='D')})
_cal['DIA_SEMANA'] = _cal.FECHA.dt.dayofweek.map(lambda i: DIAS_ES[i])
_cal['FERIADO'] = _cal.FECHA.dt.strftime('%Y-%m-%d').map(FERIADOS)
_cal['TIPO_DIA'] = 'Hábil'
_cal.loc[_cal.FECHA.dt.dayofweek >= 5, 'TIPO_DIA'] = 'Fin de semana'
_cal.loc[_cal.FERIADO.notna(), 'TIPO_DIA'] = 'Feriado'
_cal['MES'] = _cal.FECHA.dt.strftime('%Y-%m')
_cnt = pd.to_datetime(D.FECHA).value_counts()
_cal['Tickets'] = _cal.FECHA.map(_cnt).fillna(0).astype(int)
_cal['FECHA'] = _cal.FECHA.dt.date
DNH = _cal[_cal.TIPO_DIA != 'Hábil'][['FECHA','DIA_SEMANA','TIPO_DIA','FERIADO','MES','Tickets']].reset_index(drop=True)
rdn = DNH.groupby('MES').agg(Sabados=('DIA_SEMANA', lambda x: (x == 'Sábado').sum()), Domingos=('DIA_SEMANA', lambda x: (x == 'Domingo').sum()),
        Dias_no_habiles=('FECHA','size')).reset_index()
_fw = DNH[(DNH.TIPO_DIA == 'Feriado') & ~DNH.DIA_SEMANA.isin(['Sábado','Domingo'])].groupby('MES').size().rename('Feriados_lun_a_vie')
rdn = rdn.merge(_fw.reset_index(), on='MES', how='left').fillna({'Feriados_lun_a_vie': 0})
rdn['Feriados_lun_a_vie'] = rdn.Feriados_lun_a_vie.astype(int)
rdn = rdn[['MES','Sabados','Domingos','Feriados_lun_a_vie','Dias_no_habiles']]
rdn = rdn.merge(_cal.groupby('MES').size().rename('Dias_mes').reset_index(), on='MES')
rdn['Dias_habiles'] = rdn.Dias_mes - rdn.Dias_no_habiles
rdn = pd.concat([rdn, pd.DataFrame([dict(MES='Total', **{c: rdn[c].sum() for c in rdn.columns if c != 'MES'})])])
fer = pd.DataFrame([{'FECHA': pd.Timestamp(k).date(), 'DIA_SEMANA': DIAS_ES[pd.Timestamp(k).dayofweek], 'FERIADO': v,
                     'Tickets': int((D.FERIADO == v).sum())} for k, v in FERIADOS.items()])
sheets = [('Datos', D), ('Dias_no_habiles', DNH), ('Resumen_dias_no_habiles', rdn), ('Tickets_dias_no_habiles', NH), ('Resumen_tipo_dia', rd), ('Feriados_2026', fer), ('Catalogo_Temas', cat), ('Correos_por_mes', g), ('Correos_por_tema', mo), ('Tema_x_mes', mx), ('Tema_x_mes_%', mxp),
          ('Top50_usuarios', tu), ('Usuario_x_tema', ut), ('Cambios_Sin_tema', cam), ('Derivaciones', der),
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
print(n, 'filas'); print(mo.to_string()); print(g.to_string()); print(tu.head(3).to_string())
print(D.METODO_TEMA.value_counts().to_string())
