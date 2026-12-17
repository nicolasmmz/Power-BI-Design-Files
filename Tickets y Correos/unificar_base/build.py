import sys; sys.path.insert(0,'/tmp/gen')
import pandas as pd
from clf import prep, model
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils import get_column_letter
OUT=sys.argv[1]
m=pd.read_pickle('/tmp/wk_m.pkl')
m=prep(m)
L=m[m.TEMA.notna()]; N=m[m.TEMA.isna()]
mdl=model().fit(L[['DETALLE','cod']],L.TEMA)
m.loc[N.index,'TEMA']=mdl.predict(N[['DETALLE','cod']])
m['TEMA_INFERIDO']=0; m.loc[N.index,'TEMA_INFERIDO']=1
m['DETALLE']=m.DETALLE.where(m.DETALLE.ne('nan')&m.DETALLE.ne(''),None)
m['ES_CORREO']=m.DETALLE.fillna('').str.lower().str.contains('correo').astype(int)
m['MES']=m.FECHA.dt.strftime('%Y-%m')
m['ARCHIVO_ORIGEN']=m.ARCHIVO.str.replace('_',' ')
m['TEMA_CODIGO_ORIGEN']=m.TEMA_cod
for c in ['ORIGEN','CATEGORIA','DIAS']: m[c]=pd.to_numeric(m[c]).astype('Int64')
m=m.sort_values(['FECHA','ARCHIVO'],kind='stable')
cols=['SOLICITANTE','ORIGEN','CATEGORIA','TEMA','RESOLUTOR','DETALLE','FECHA','DIAS','ESTADO','ARCHIVO_ORIGEN','MES','ES_CORREO','TEMA_CODIGO_ORIGEN','TEMA_INFERIDO']
D=m[cols].reset_index(drop=True)
g=D.groupby('MES').agg(Tickets=('TEMA','size'),Tickets_correo=('ES_CORREO','sum')).reset_index()
tot=pd.DataFrame([{'MES':'Total','Tickets':g.Tickets.sum(),'Tickets_correo':g.Tickets_correo.sum()}]); g=pd.concat([g,tot]); g['% correo']=(g.Tickets_correo/g.Tickets).round(4)
mo=D.groupby('TEMA').agg(Tickets=('TEMA','size'),Tickets_correo=('ES_CORREO','sum')).sort_values('Tickets',ascending=False).reset_index(); mo['% del total']=(mo.Tickets/len(D)).round(4)
mx=pd.crosstab(D.TEMA,D.MES,margins=True,margins_name='Total').reset_index()
t10=D.groupby('SOLICITANTE').ES_CORREO.sum().sort_values(ascending=False,kind='stable').head(10).rename('Tickets_correo').reset_index()
tu=D.groupby('SOLICITANTE').agg(Tickets_total=('TEMA','size'),Tickets_correo=('ES_CORREO','sum')).sort_values(['Tickets_correo','Tickets_total'],ascending=False).head(10).reset_index()
wb=Workbook(); wb.remove(wb.active)
for name,df in [('Tickets_por_mes',g),('Motivos',mo),('Motivo_x_mes',mx),('Top10_correo',t10),('Top10_usuarios_total',tu),('Datos',D)]:
    ws=wb.create_sheet(name); ws.append(list(df.columns))
    for r in df.itertuples(index=False):
        ws.append([None if pd.isna(v) else (v.to_pydatetime().date() if isinstance(v,pd.Timestamp) else (int(v) if hasattr(v,'__int__') and not isinstance(v,(str,float)) else v)) for v in r])
    for c in ws[1]: c.font=Font(bold=True,color='FFFFFF'); c.fill=PatternFill('solid',fgColor='AB0F0F'); c.alignment=Alignment(horizontal='center')
    for i,col in enumerate(df.columns,1):
        ws.column_dimensions[get_column_letter(i)].width=min(60,max(10,len(str(col))+2,int(df[col].astype(str).str.len().quantile(.95))+2 if len(df) else 10))
        if col in ('% correo','% del total'):
            for c in ws.iter_cols(min_col=i,max_col=i,min_row=2): [setattr(x,'number_format','0.0%') for x in c]
        if col=='FECHA':
            for c in ws.iter_cols(min_col=i,max_col=i,min_row=2): [setattr(x,'number_format','dd-mm-yyyy') for x in c]
    ws.freeze_panes='A2'
    if name=='Datos': ws.auto_filter.ref=ws.dimensions
wb.save(OUT)
print(g.to_string()); print(mo.to_string()); print(t10.to_string())
print('inferidos', D.TEMA_INFERIDO.sum(), D[D.TEMA_INFERIDO==1].TEMA.value_counts().to_string())
