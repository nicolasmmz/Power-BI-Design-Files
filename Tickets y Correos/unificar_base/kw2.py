import re
from kw import norm
DERIV = "Derivaciones a otras áreas"
# rules: (tema, [regex on normalized text]) evaluated in order
DERIV_RX = [r'\bsub ?contratos?\b', r'\bcontratos?\b(?!.*firma (electronica|digital))', r'rendici', r'\brendir\b', r'reembolso', r'\bgastos?\b', r'factura',
 r'cotizaci', r'\bcobros?\b', r'acta de entrega cof', r'\bcof\b', r'vacaciones', r'reclutamiento', r'\bcargos?\b', r'plazo fijo', r'salarial', r'desvi[a-z]*ulacion', r'petroleo', r'combustible',
 r'\bcompras?\b', r'medio de pago', r'contabiliza', r'capacitaci', r'evaluacion', r'\bremesas?\b(?!.*sistema)', r'liquidaci', r'finiquito', r'\bsueldo', r'\bbono',
 r'licitaci', r'presupuesto', r'\boc\b', r'orden de compra', r'proveedor', r'traspaso de rol', r'\brol privado', r'\bincentiv', r'\bpago\b', r'\bpagos\b', r'arriendo', r'plan de salud', r'convenio de practica', r'recursos humanos', r'tarifa', r'cambio de moneda', r'garantia', r'\bboleta', r'\beepp\b', r'parte denuncia', r'\bventas\b', r'auditor', r'unidades entregadas', r'cambio (de )?fecha', r'fecha termino', r'transporte', r'webinar', r'invitaci', r'reunion', r'comite', r'encuesta', r'cierre acciones', r'\bseals\b', r'\bggcc\b', r'anulacion', r'coordinaci', r'dependencia', r'cambio de direccion', r'informes? de avance', r'contabilidad']
STRONG_IT = [re.compile(x) for x in [r'correo', r'\bmail', r'enrolamiento', r'usuario', r'sistema', r'impresi', r'plataforma', r'descarg', r'codigo', r'material', r'pedido', r'\bsap\b']]
SUPP = [
 ("Antivirus y Seguridad", [r'alerta de seguridad', r'sospechos', r'estafa', r'phishing', r'\bspam']),
 ("Asistencia Remota", [r'remot', r'teletrabajo']),
 ("Respaldo de Información", [r'recuperar archivos', r'respaldo', r'archivos? (borrad|perdid)']),
 ("Impresoras e Insumos", [r'impres', r'imprimi', r'impreosra', r'\bscan', r'escaner', r'toner']),
 ("Soporte Hardware y Rendimiento", [r'\bnb\b', r'monitor', r'hdmi', r'no enciende', r'encendido', r'sistema operativo', r'teclado', r'mouse', r'pantalla', r'cargador', r'audifono', r'disco', r'falta de espacio', r'\bram\b', r'docking', r'adaptador', r'laptop', r'nostebook', r'conector', r'\busb\b', r'bluetooth', r'camaras?']),
 ("Activación y Errores Office/Windows", [r'office', r'offise', r'ofiice', r'outlook', r'teams', r'windows', r'onedrive', r'sharepoint']),
 ("Navegadores y Portales Web", [r'navegador', r'\bpagina', r'\blink\b', r'\burl\b', r'\bweb\b', r'pagina bloq', r'sitio']),
 ("Accesos, VPN y Contraseñas", [r'contr[a-z]?se[nñ]a', r'credencial', r'inicio (de )?ses', r'iniciar (de )?se[cs]', r'desbloque', r'bloqueo de (cuenta|usuario|powerbi|tablero)', r'cuenta bloquead', r'\bingres', r'acceder', r'\bacceso', r'alta de usuario', r'\bpib\b', r'powerbi', r'tablero', r'ficha personal', r'\bmatriz\b', r'reset', r'restablec', r'reestablec', r'\bsesion', r'contars', r'coontras', r'accseo', r'user y pass', r'\bad\b', r'perfil', r'dominio', r'bloqueos?\b']),
 ("Logística y Despacho SOLPED", [r'encomienda', r'despacho', r'\bdhl\b', r'courier', r'retiro', r'entrega de (equipo|notebook)']),
 ("Plataformas, Redes y Otros Servicios", [r'correo', r'\bmail', r'casilla', r'presto', r'zwcad', r'auto ?cad', r'autodesk', r'\bproject\b', r'adobe', r'apps? script', r'google', r'gemini', r'\bapps?\b', r'cluster', r'internet', r'se[nñ]al', r'\bred\b', r'wifi', r'celular', r'\blinea', r'movistar', r'telefon', r'firma', r'enrolamiento', r'bodega facil', r'gestor', r'hallazgo', r'click ?up', r'post ?venta', r'\btrx\b', r'maestro', r'licencia', r'instala', r'script', r'powershell', r'firewall', r'espacio', r'plataforma', r'sistema', r'software', r'programa', r'\bsap\b', r'usuario', r'cuenta', r'permiso', r'anexo', r'extension', r'\bcollaborate', r'digital', r'\bdatos\b', r'archivo', r'\blotes?\b', r'reserva', r'\bguias?\b', r'\bgd\b', r'material', r'\bhes\b', r'co[i]?digo', r'\bbf\b', r'me2j', r'\bzmm', r'\btx\b', r'\bmiro\b', r'data ?studio', r'visualiza', r'dwg', r'\bcad\b', r'acrobat', r'adove', r'carpeta', r'\bsci\b', r'\bafe\b', r'formulario', r'chilexpress', r'enlace', r'\bia\b', r'cortex', r'\bvids\b', r'token', r'aplicaci', r'organigrama', r'wi-?fi', r'delivery status', r'estacionamiento', r'cooreo', r'gmail', r'almacen', r'ampliar', r'ampliacion', r'tutorial', r'paso a paso', r'descarga', r'rebaja', r'habilitaci', r'builder', r'control de avance', r'\bst\b', r'\bsgl\b', r'oficce', r'version', r'access']),
]
CD=[re.compile(x) for x in DERIV_RX]
CS=[(t,[re.compile(x) for x in xs]) for t,xs in SUPP]
def deriv(text):
    t=norm(text)
    if any(p.search(t) for p in STRONG_IT): return None
    for p in CD:
        m=p.search(t)
        if m: return m.group(0)
    return None
def supp(text):
    t=norm(text)
    for tema,ps in CS:
        for p in ps:
            m=p.search(t)
            if m: return tema, m.group(0)
    return None, None
