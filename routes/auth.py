from flask import Blueprint, flash, render_template, redirect, url_for, session, request
from utils.auth_utils import login_required,admin_required

from models.models import *
from db import db


# routes
auth = Blueprint(
    "auth",
    __name__,
    url_prefix = '/auth'
)


# /login route
@auth.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        
        email = request.form.get("email")
        password = request.form.get("password")
        
        user = User.query.filter_by(email=email).first()
        
        if not user or not user.check_password(password):
            flash("Invalid email or password", "danger")
            return redirect(url_for("auth.login"))
        
        session["user_id"] = user.id
        session["role"] = user.role.value
        
        flash("Logged in successfully", "success")
        
        if user.role == UserRole.ADMIN:
            return redirect(url_for("admin.admin_dashboard"))
        
        elif user.role == UserRole.TREKKER:
            return redirect(url_for("user.user_dashboard"))
        
        elif user.role == UserRole.STAFF:
            return redirect(url_for("staff.staff_dashboard"))
        
    return render_template("login.html")



@auth.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        data = request.form

        name = data.get("name")
        email = data.get("email")
        mobile_number = data.get("mobile_number")
        password = data.get("password")
        confirm_password = data.get("confirm_password")

        if password != confirm_password:
            flash("Passwords do not match.", "danger")
            return redirect(url_for("auth.register"))

        existing_user = User.query.filter_by(email=email).first()

        if existing_user:
            flash("Email already registered.", "danger")
            return redirect(url_for("auth.register"))

        user = User(
            name=name,
            email=email,
            mobile_number=mobile_number,
            role=UserRole.TREKKER
        )

        user.set_password(password)

        db.session.add(user)
        db.session.commit()

        flash("Registration successful. Please login.", "success")
        return redirect(url_for("auth.login"))

    return render_template("register.html")
    

@auth.route("/logout")
def logout():
    session.clear()
    flash("logged out successfully", "success")
    return redirect(url_for("auth.login"))