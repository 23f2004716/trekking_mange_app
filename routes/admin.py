from flask import Blueprint, render_template, request, flash, redirect, url_for
from utils.auth_utils import login_required, admin_required
from sqlalchemy import or_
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
    total_staff = User.query.filter_by(role=UserRole.STAFF).count()
    total_treks = Trek.query.count()
    total_booking = Booking.query.count()
    total_revenue = (
        db.session.query(
            db.func.sum(Booking.amount)
        ).scalar() or 0
    )
    approved_treks = Trek.query.filter_by(
        status=TrekStatus.APPROVED
    ).count()
    
    pending_treks = Trek.query.filter_by(
        status=TrekStatus.PENDING
    ).count()
    
    recent_staff = (
        User.query
        .filter_by(role=UserRole.STAFF)
        .order_by(User.created_at.desc())
        .limit(5)
        .all()
    )
    
    recent_users = (
    User.query
    .filter_by(role=UserRole.TREKKER)
    .order_by(User.created_at.desc())
    .limit(5)
    .all()
    )
    
    user_data = []
    
    for user in recent_users:
        user_data.append({
            "id": user.id,
            
            "name": user.name,
            
            "email": user.email,
            
            "phone": user.mobile_number,
            
            "active": user.is_active
        })
    
    recent_bookings = (
        Booking.query
        .order_by(
            Booking.created_at.desc()
        )
        .limit(5)
        .all())
    
    booking_data = []
    
    for booking in recent_bookings:
        
        booking_data.append({
            
            "id": booking.id,
            "user": booking.user.name,
            "trek": booking.trek.name,
            "amount": booking.amount,
            "status": booking.status.value,
            "payment_status": booking.payment_status.value,
            "booking_date": booking.booking_date.strftime("%d %b %Y")

        })
    
    recent_trek = (
        Trek.query
        .order_by(
            Trek.created_at.desc()
        ).all()
    )

    recent_trek_data = []

    for trek in recent_trek:

        recent_trek_data.append({

            "id": trek.id,
            "name": trek.name,
            "location": trek.destination,
            "difficulty": trek.difficulty.value,
            "duration":trek.duration,
            "price": trek.price,
            "status": trek.status.value,
            "total_slots":trek.total_slots,
            "available_slots": trek.available_slots,

            "staff":trek.staff
 
        })
        
    staff_members = User.query.filter_by(
        role=UserRole.STAFF
    ).all()
    
    return render_template(
        "admin/dashboard.html", 
        total_treks=total_treks,
        total_users=total_users,
        total_staff=total_staff,
        total_booking=total_booking,
        total_revenue=total_revenue,
        approved_treks=approved_treks,
        pending_treks=pending_treks,

        recent_bookings=booking_data,
        recent_treks=recent_trek_data,

        recent_staff=recent_staff,
        staff_members=staff_members,
        recent_users=user_data
    )
    
@admin.route("/search", methods=["GET"])
@login_required
@admin_required
def search():
    query = request.args.get("query", "")
    print("Search Query:", query)
    scope = request.args.get("scope", "")
    
    if not query:
        flash("Please enter something to search.", "warning")
        return redirect(url_for("admin.admin_dashboard"))
    
    results = []
    
    if scope == "trek":
        
        results = Trek.query.filter(
            or_(
                Trek.name.ilike(f"%{query}%"),
                Trek.destination.ilike(f"%{query}%"),
                Trek.description.ilike(f"%{query}%"),
                Trek.difficulty.cast(db.String).ilike(f"%{query}%"),
                Trek.status.cast(db.String).ilike(f"%{query}%")
            )
        ).all()
        
        
        return render_template(
            "admin/search_result.html",
            scope="trek",
            results=results
        )
        
    elif scope == "user":
        print("Searching for users with query:", query)
        
        results = User.query.filter(
            User.role == UserRole.TREKKER
        ).filter(
            or_(
                User.name.ilike(f"%{query}%"),
                User.email.ilike(f"%{query}%"),
                User.mobile_number.ilike(f"%{query}%")
            )
        ).all()
        
        return render_template(
            "admin/search_result.html",
            scope="user",
            results = results
        )
        
    elif scope == "staff":
        
        results = User.query.join(StaffProfile).filter(
            User.role == UserRole.STAFF
        ).filter(
            or_(
                User.name.ilike(f"%{query}%"),
                User.email.ilike(f"%{query}%"),
                User.mobile_number.ilike(f"%{query}%"),
                
                StaffProfile.destination.ilike(f"%{query}%"),
                StaffProfile.address.ilike(f"%{query}%"),
                StaffProfile.description.ilike(f"%{query}%"),
                
                StaffProfile.contact_number.ilike(f"%{query}%")
            )
        ).all()
        
        return render_template(
            "admin/search_result.html",
            scope="staff",
            results=results
        )
        
    flash("Invalid search option.", "danger")
    return redirect(url_for("admin.admin_dashboard"))



from datetime import datetime

@admin.route("/trek/create", methods=["GET", "POST"])
@login_required
@admin_required
def create_trek():

    if request.method == "POST":
        data = request.form

        trek = Trek(
            name=data["name"],
            destination=data["destination"],
            difficulty=TrekDifficulty(data["difficulty"].strip().lower()),
            duration=int(data["duration"]),
            price=float(data["price"]),
            total_slots=int(data["total_slots"]),
            available_slots=int(data["available_slots"]),
            start_date=datetime.strptime(data["start_date"], "%Y-%m-%d").date(),
            end_date=datetime.strptime(data["end_date"], "%Y-%m-%d").date(),
            assigned_staff_id=int(data["assigned_staff_id"]) if data.get("assigned_staff_id") else None,
            status=TrekStatus(data["status"]),
            description=data.get("description"),
            image_url=data.get("image_url")
        )

        db.session.add(trek)
        db.session.commit()

        flash("Trek created successfully.", "success")
        return redirect(url_for("admin.admin_dashboard"))

    return render_template("admin/create_trek.html")



@admin.route("/create_staff", methods=["POST"])
@login_required
@admin_required
def create_staff():

    data = request.form

    if User.query.filter_by(email=data.get("email")).first():
        flash("Email already exists.", "danger")
        return redirect(url_for("admin.staffs"))

    if User.query.filter_by(mobile_number=data.get("mobile_number")).first():
        flash("Mobile number already exists.", "danger")
        return redirect(url_for("admin.staffs"))

    try:
        user = User(
            name=data.get("name"),
            email=data.get("email"),
            mobile_number=data.get("mobile_number"),
            role=UserRole.STAFF,
            is_active=True
        )

        user.set_password(data.get("password"))

        db.session.add(user)
        db.session.flush()

        joining_date = None
        if data.get("joining_date"):
            joining_date = datetime.strptime(
                data.get("joining_date"),
                "%Y-%m-%d"
            )

        profile = StaffProfile(
            user_id=user.id,
            experience_years=int(data.get("experience_years", 0)),
            address=data.get("address"),
            contact_number=data.get("contact_number"),
            destination=data.get("destination"),
            description=data.get("description"),
            status=data.get("status") == "1",
            is_approved=data.get("is_approved") == "1",
            joining_date=joining_date
        )

        db.session.add(profile)
        db.session.commit()

        flash("Staff created successfully.", "success")

    except Exception as e:
        db.session.rollback()
        flash(str(e), "danger")

    return redirect(url_for("admin.admin_dashboard"))

@admin.route("/trek/<int:trek_id>/edit", methods=["GET", "POST"])
@login_required
@admin_required
def edit_trek(trek_id):

    trek = Trek.query.get_or_404(trek_id)

    if request.method == "POST":
        data = request.form

        trek.name = data["name"]
        trek.destination = data["destination"]
        trek.difficulty = TrekDifficulty(data["difficulty"])
        trek.duration = int(data["duration"])
        trek.price = float(data["price"])
        trek.total_slots = int(data["total_slots"])
        trek.available_slots = int(data["available_slots"])
        trek.start_date = datetime.strptime(data["start_date"], "%Y-%m-%d").date()
        trek.end_date = datetime.strptime(data["end_date"], "%Y-%m-%d").date()
        trek.status = TrekStatus(data["status"])
        trek.assigned_staff_id = (
            int(data["assigned_staff_id"])
            if data.get("assigned_staff_id")
            else None
        )
        trek.description = data["description"]

        db.session.commit()

        flash("Trek updated successfully!", "success")
        return redirect(url_for("admin.admin_dashboard"))

    # Fetch all staff members for the dropdown
    staff_members = User.query.filter_by(role=UserRole.STAFF).all()

    return render_template(
        "admin/edit_trek.html",
        trek=trek,
        staff_members=staff_members
    )
    
    
    
    
    
    
@admin.route("/trek/<int:trek_id>/delete", methods=["POST"])
@login_required
@admin_required
def delete_trek(trek_id):
    
    trek = Trek.query.get_or_404(trek_id)
    
    db.session.delete(trek)
    db.session.commit()
    
    flash("Trek Deleted Successfully", "success")
    
    return redirect(url_for("admin.admin_dashboard"))


@admin.route("/user/<int:user_id>/blacklisted", methods=["POST"])
@admin_required
def blacklist_user(user_id):
    
    user = User.query.get_or_404(user_id)
    
    user.is_active = False
    user.blacklist_reason = request.form.get(
        "reason",
        "Blacklisted by Admin"
    )
    
    db.session.commit()
    
    flash(f"{user.name} has been blacklisted.", "warning")
    
    return redirect(request.referrer or url_for("admin.admin_dashboard"))


@admin.route("/user/<int:user_id>/unblacklist", methods=["POST"])
@admin_required
def unblacklist_user(user_id):
    
    user = User.query.get_or_404(user_id)
    
    user.is_active = True
    user.blacklist_reason = None
    db.session.commit()
    
    flash(f"{user.name} is active again.", "success")
    
    return redirect(request.referrer or url_for("admin.admin_dashboard"))
    

@admin.route("/staff/<int:user_id>/toggle-status", methods=["POST"])
@admin_required
def toggle_staff_status(user_id):
    
    user = User.query.get_or_404(user_id)

    if not user.profile:
        flash("Staff profile not found.", "danger")
        return redirect(request.referrer)
    
    user.profile.status = not user.profile.status
    
    db.session.commit()
    
    flash("Staff avilability updated.", "success")
    
    return redirect(request.referrer or url_for("admin.admin_dashboard"))
    

@admin.route("/reports")
@login_required
@admin_required
def reports():

    total_users = User.query.filter_by(
        role=UserRole.TREKKER
    ).count()

    total_staff = User.query.filter_by(
        role=UserRole.STAFF
    ).count()

    total_treks = Trek.query.count()

    total_bookings = Booking.query.count()

    booked = Booking.query.filter_by(
        status=BookingStatus.BOOKED
    ).count()

    completed = Booking.query.filter_by(
        status=BookingStatus.COMPLETED
    ).count()

    cancelled = Booking.query.filter_by(
        status=BookingStatus.CANCELLED
    ).count()

    total_revenue = (
        db.session.query(db.func.sum(Booking.amount))
        .filter(Booking.payment_status == PaymentStatus.PAID)
        .scalar()
    ) or 0

    approved_treks = Trek.query.filter_by(
        status=TrekStatus.APPROVED
    ).count()

    pending_treks = Trek.query.filter_by(
        status=TrekStatus.PENDING
    ).count()

    return render_template(
        "admin/reports.html",
        total_users=total_users,
        total_staff=total_staff,
        total_treks=total_treks,
        total_bookings=total_bookings,
        booked=booked,
        completed=completed,
        cancelled=cancelled,
        total_revenue=total_revenue,
        approved_treks=approved_treks,
        pending_treks=pending_treks,
    )

@admin.route("/settings")
@login_required
@admin_required
def settings():
    return render_template("admin/settings.html")
 
@admin.route("/staff/<int:user_id>/toggle-approval", methods=["POST"])
@admin_required
def toggle_staff_approval(user_id):

    user = User.query.get_or_404(user_id)

    if not user.profile:
        flash("Staff profile not found.", "danger")
        return redirect(request.referrer)

    user.profile.is_approved = not user.profile.is_approved

    db.session.commit()

    flash("Staff approval updated.", "success")

    return redirect(request.referrer or url_for("admin.admin_dashboard"))
 
   
@admin.route("/approve_staff/<int:staff_id>")
@login_required
@admin_required
def approve_staff(staff_id):
    profile = StaffProfile.query.filter_by(
        user_id = staff_id
    ).first_or_404()

    profile.status = StaffStatus.ACTIVE
    profile.is_approved = StaffStatus.APPROVED
    
    db.session.commit()
    
    flash("Staff Approved Successfully", "success")
    return redirect(url_for("admin.admin_dashboard"))