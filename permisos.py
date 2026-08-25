from functools import wraps
from flask import session, redirect, url_for, flash

def requiere_autenticacion(f):
    @wraps(f)
    def funcion_decorada(*args, **kwargs):
        if 'usuario_id' not in session:
            flash('Por favor, inicia sesión para continuar.', 'warning')
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return funcion_decorada

def requiere_admin(f):
    @wraps(f)
    def funcion_decorada(*args, **kwargs):
        if 'usuario_id' not in session:
            flash('Por favor, inicia sesión para continuar.', 'warning')
            return redirect(url_for('login'))
        
        if session.get('usuario_rol') != 'admin':
            flash('Acceso denegado. Se necesitan permisos de administrador.', 'danger')
            return redirect(url_for('inicio'))
            
        return f(*args, **kwargs)
    return funcion_decorada