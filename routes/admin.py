from flask import Blueprint, render_template, request, flash, redirect, url_for
from utils.auth_utils import login_required, admin_required
from models.models import *
from db import db

admin = Blueprint(
    "admin", 
    __name__,
    url_prefix = '/admin'
)


@admin.route("/dashboard")
@login_required
@admin_required
def admin_dashboard():
    print("ADMIN DASHBOARD REACHED")
    total_users = User.query.filter_by(role=UserRole.TREKKER).count()
    total_staffs = User.query.filter_by(role=UserRole.STAFF).count()
    total_treks = Trek.query.count()
    
    recent_bookings = Booking.query.order_by(
        Booking.created_at.desc()
    ).limit(5).all()
    
    return render_template("admin/dashboard.html", total_users=total_users,
                           total_staffs=total_staffs,
                           total_treks=total_treks,
                           recent_bookings=recent_bookings)


@admin.route("/trek/create", methods=["GET", "POST"])
@login_required
@admin_required
def create_trek():
    
    if request.method == "POST":
        data = request.form
        trek = Trek(
            name = data.get("name"),
            destination = data.get("destination"),
            difficulty = data.get("difficulty"),
            duration = data.get("duration"),
            total_slots = data.get("total_slots"),
            available_slots = data.get("available_slots"),
            price = data.get("price"),
            description = data.get("description"),
            image_url = data.get("image_url"),
            start_date = data.get("start_date"),
            end_date = data.get("end_date"),
            status = TrekStatus.PENDING,
            
        )
        
        db.session.add(trek)
        db.session.commit()
        flash("Trek Created Successfully", "success")
        return redirect(url_for("admin.admin_dashboard"))
    
    return render_template("admin/create_trek.html")



@admin.route("/approve_staff/<int:staff_id>")
@login_required
@admin_required
def approve_staff(user_id):
    profile = StaffProfile.query.filter_by(
        user_id = user_id
    ).first_or_404()

    profile.status = StaffStatus.ACTIVE
    profile.is_approved = StaffStatus.APPROVED
    
    db.session.commit()
    
    flash("Staff Approved Successfully", "success")
    return redirect(url_for("admin.admin_dashboaard"))