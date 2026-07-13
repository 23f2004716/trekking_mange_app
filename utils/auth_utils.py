from functools import wraps
from flask import session, redirect, url_for, flash
from models.models import *

def login_required(f):
    @wraps(f)
    def decorated_func(*args, **kwargs):
        if 'user_id' not in session:
            flash('Please log in to access this page.', 'error')
            return redirect(url_for('auth.login'))
        return f(*args, **kwargs)
    return decorated_func

def role_required(role):
    def decorator(f):
        @wraps(f)
        def wrapper(*args, **kwargs):

            if 'user_id' not in session:
                flash("Please log in to access this page.", "warning")
                return redirect(url_for('auth.login'))

            stored_role = session.get('role')
            required_role = role.value if isinstance(role, UserRole) else role

            if str(stored_role).lower() != str(required_role).lower():
                flash("You do not have permission to access this page.", "danger")
                return redirect(url_for('auth.login'))

            return f(*args, **kwargs)

        return wrapper
    return decorator

def admin_required(f):
    @wraps(f)
    def decorated_func(*args, **kwargs):
        if 'user_id' not in session:
            flash('Please log in to access this page.', 'error')
            return redirect(url_for('auth.login'))
        
        if session.get('role') != UserRole.ADMIN.value:
            flash('You do not have permission to access this page.', 'error')
            return redirect(url_for('auth.login'))
        
        return f(*args, **kwargs)
    return decorated_func

def staff_required(f):
    @wraps(f)
    def decorated_func(*args, **kwargs):
        if 'user_id' not in session:
            flash('Please log in to access this page.', 'error')
            return redirect(url_for('auth.login'))
        
        if session.get('role') != UserRole.STAFF.value:
            flash('You do not have permission to access this page.', 'error')
            return redirect(url_for('auth.login'))
        
        return f(*args, **kwargs)
    return decorated_func


def trekker_required(f):
    @wraps(f)
    def decorated_func(*args,**kwargs):
        if 'user_id' not in session:
            flash('Please login to access this page.', 'error')
            return redirect (url_for('auth.login'))
        
        if session.get('role') != UserRole.TREKKER.value:
            flash('You do not have permission to access this page.', 'error')
            return redirect(url_for('auth.login'))
        
        return f(*args, **kwargs)
    return decorated_func