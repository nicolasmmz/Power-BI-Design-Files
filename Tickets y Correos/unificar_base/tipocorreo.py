import re, sys; sys.path.insert(0,'/tmp/gen')
from kw import norm
TIPOS = [
 ("Seguridad / correo sospechoso", [r'sospechos', r'malicios', r'virus', r'spam', r'advertencia', r'phishing']),
 ("Solicitud de correo vía SOLPED", [r'solped']),
 ("Cambio de correo en firma electrónica / subcontrato", [r'firma', r'enrol', r'subcontrato', r'\bsc\b']),
 ("Clave / contraseña de correo", [r'clave', r'contrase', r'password', r'\bpass\b']),
 ("Respaldo / restauración de correos", [r'respaldo', r'restaura', r'recuperacion (de )?correos', r'recuperacion correos', r'recuperacion de correo']),
 ("Bloqueo / desbloqueo de correo", [r'bloque', r'desbloq', r'deshabilitad']),
 ("Problemas de acceso al correo", [r'acceso', r'acceder', r'ingres', r'inicio de sesion', r'sesion', r'restablecer', r'resetear', r'recuperar']),
 ("Baja / inhabilitación de correo", [r'\bbaja', r'inhabilit', r'elimina']),
 ("Casillas genéricas / grupos", [r'grupo', r'generic', r'transversal', r'permiso casilla', r'casilla de correo$', r'consulta casilla', r'problema con casilla']),
 ("Creación / habilitación de correo", [r'creaci', r'habilita', r'activaci', r'activar', r'reactiva', r'nueva', r'\balta\b', r'solicitud (de )?correo', r'solicitud (urgente )?correo', r'solicitud de casilla', r'cuentas? de correo', r'correo para']),
 ("Cambio / actualización de correo", [r'cambio', r'modifica', r'actualiza', r'dominio', r'extension', r'corregir']),
 ("Envío / recepción / almacenamiento", [r'recib', r'envi', r'recepcion', r'rebote', r'delivery', r'almacen', r'espacio', r'visuali', r'notificacion', r'formato']),
]
C=[(t,[re.compile(x) for x in xs]) for t,xs in TIPOS]
def tipo_correo(text):
    t=norm(text)
    for tipo,ps in C:
        if any(p.search(t) for p in ps): return tipo
    return "Consulta / problema general de correo"
