import re, unicodedata
def norm(s):
    s=unicodedata.normalize('NFKD',str(s).lower()); return ''.join(c for c in s if not unicodedata.combining(c))
RAW = [
 ("0000",["soporte","Reinicio computador","mantencion","Servicio tecnico para computador","pc","notebook","falla en notebook","lentitud en notebook","no enciende pc","bateria","mas ram","drivers","sin audio","no me funciona algo en el notebook","lento","problema de camara","problema audio","Computador","computador problema software","microfono","computador no funciona"]),
 ("0001",["respaldo de informacion","copia de informacion","cambio de equipo","respaldo de informacion de equipo"]),
 ("0003",["consulta por despacho de solped","se enviaron los equipos solicitados","envió","equipos","necesito equipos","donde vienen","alguna información sobre los equipos","APOYO CON SOLPED","SOLPED"]),
 ("0004",["en que estado esta esta solped","estado de solicitud","estado de casilla","creacion de casilla solped"]),
 ("0005",["pantallazo azul","cambio de disco duro"]),
 ("0006",["agregar usuario a pc","reacondicionar equipo","pc nuevo","agregar usuario a equipos"]),
 ("0007",["reambios de componentes computacionales","solicitud de recambio","cambio de memoria ram"]),
 ("0008",["remasterización de equipos computacional","formateo de equipo","formateo de pc","formateo de notebook","masterización de equipo"]),
 ("0009",["subir al dominio pc","perdida de confianza","dominio corporativo"]),
 ("00010",["recambio de equipoamiento"]),
 ("00011",["coordinacion para enviar equipos"]),
 ("00016",["problemas con antivirus","antivirus","virus","error en antivirus","eset no actualiza"]),
 ("00017",["licencia de windows expirada activar","acticacion de office","error en office","excel","word","power point","error","activacion","productos","microsoft","cuenta de office","ayuda con cuenta de office","Activación office","office 365","actualización de office"]),
 ("00018",["licencia de office","Consulta licencia office","licencia de office expirada","activar licencia de office","Mensaje office","falla en office","aviso de office","licencia vencida","Solicitud de activación licencia office","ACTUALIZACIONES DE OFFICE"]),
 ("00019",["parches de sap"]),
 ("0020",["chrome","problemas navegador","no me cargar el navegador","google no busca","no me carga el portal de salfa","salfa","portal"]),
 ("0021",["tomar remoto","revisar remoto","tomar control remoto","teamviewer","endpoint"]),
 ("0022",["instalación de impresora","impresora","insumo impresora","toner","ayuda a imprimir"]),
 ("0024",["vpn","clave","Actualización Contraseña PC","expira","vence","no puedo ingresar a remuneraciones","remuneraciones","pbi","portal","Aplicacion no corporativa","acceso","salfa","reporte","power bi","web bi","problemas para ingreso a plataforma powerbi","sin poder conectar","fallo conexión de globalprotect","Problemas conexión Global","Bloqueado ingreso a sistema","Global","globalprotec","iNGRESO AL SISTEMA","global protect","Actualizar cuenta","reseteo","contraseña","PROBLEMAS PARA ACCEDER A CONTROL DE AVANCE WEB","reseteo contraseña","reinicio contraseña","ingreso a plataforma","ingreso intranet","ingreso a plataforma firma electronica","globalprotect - fallo","intranet","Actualización de GlobalProtect"]),
 ("0029",["devolucion","equipo","devolución de equipo"]),
 ("9999",["crear proveedores","crea","proveedor","firma electrónica","solicitudes de insumos","ssoma","paes","nueva casilla","clave de sap","sap","conexión en sala de ventas quillota","drive","google drive","sai","autocad","licencia auto cad civil","habilitación carga firma","habilitar","mi ficha","ingreso a firma electronica","rol trubutario","correos corporativos","plataforma firma electronica","ayuda","configuración antena starlink","liberación rendición de gastos pep","Imprimir guia","DESBLOQUEO LINEA TELEFONICA","SISTEMA SAC-RAC","Firma electronica","Consulta Casilla Correo","Celular Institucional Bloqueado","URL Bloqueada","Devolución routers","firmas electrónica","OC","liberacion","estrategia","Reserva estacionamiento","SAC","Gesco","reanudación","Plataforma AFE","Remesas","Maestro de materiales","Consulta","WIFI AHUMADA","Sin señal WIFI instalación de Ahumada","sin señal","conexion","cluster problemas","cluster espacio","Problemas con plataforma Control HH","PROBLEMAS CON CORREO ELECTRONICO","Aumento de espacio en Cluster","Rebote correo","CURSOS AFE","Sistema AFE","FACTURAS NOVA","Modificar correo","cuenta bloqueada","Habilitación Plataforma","notificaciones para firmar","Pagina bloqueada","BLOQUEADO","BLOQUEO CUENTA","PEP","pdf","SIM","AUTOEVALUACIÓN DE DESEMPEÑO","cuenta AD","Asistencia urgente","permisos","cargdor","urgente","CORREO CORPORATIVO","PROBLEMAS COTIZACION SCI","Conexión a Internet"]),
]
TEMA = {"0000":"Soporte Hardware y Rendimiento","0001":"Respaldo de Información","0003":"Logística y Despacho SOLPED","0004":"Logística y Despacho SOLPED",
 "0005":"Soporte Hardware y Rendimiento","0006":"Soporte Hardware y Rendimiento","0007":"Soporte Hardware y Rendimiento","0008":"Formateo y Masterización",
 "0009":"Soporte Hardware y Rendimiento","00010":"Logística y Despacho SOLPED","00011":"Logística y Despacho SOLPED","00016":"Antivirus y Seguridad",
 "00017":"Activación y Errores Office/Windows","00018":"Activación y Errores Office/Windows","00019":"Plataformas, Redes y Otros Servicios",
 "0020":"Navegadores y Portales Web","0021":"Asistencia Remota","0022":"Impresoras e Insumos","0024":"Accesos, VPN y Contraseñas",
 "0029":"Devolución de Equipos","9999":"Plataformas, Redes y Otros Servicios"}
KW=[]
for i,(cod,ws) in enumerate(RAW):
    for w in ws:
        n=norm(w).strip(" :")
        # short keywords: whole word; long: substring
        pat = re.compile(r'(?<![a-z0-9])'+re.escape(n)+r'(?![a-z0-9])') if len(n)<=4 else re.compile(re.escape(n))
        KW.append((cod,n,i,pat))
def match(text):
    t=norm(text); best=None
    for cod,n,i,pat in KW:
        if pat.search(t):
            key=(len(n),-i)  # most specific keyword wins; tie -> earlier category
            if best is None or key>best[0]: best=(key,cod,n)
    return (best[1],best[2]) if best else (None,None)
