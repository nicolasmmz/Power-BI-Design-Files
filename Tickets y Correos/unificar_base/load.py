import openpyxl,glob,pandas as pd
COLS=['SOLICITANTE','ORIGEN','CATEGORIA','TEMA','RESOLUTOR','DETALLE','FECHA','DIAS','ESTADO']
def load(d):
    out=[]
    for f in sorted(glob.glob(d+'/*.xlsx')):
        wb=openpyxl.load_workbook(f,read_only=True)
        for ws in wb.worksheets:
            rows=[r[:9] for r in ws.iter_rows(values_only=True)]
            rows=[r for r in rows if any(v is not None for v in r)]
            if rows and str(rows[0][0]).strip().upper()=='SOLICITANTE': rows=rows[1:]
            df=pd.DataFrame(rows,columns=COLS); df['ARCHIVO']=f.split('/')[-1]; df['HOJA']=ws.title; out.append(df)
    return pd.concat(out,ignore_index=True)
