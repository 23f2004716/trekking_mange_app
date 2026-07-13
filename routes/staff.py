from flask import (
    Blueprint,
    render_template,
    request,
    redirect,
    url_for,
    flash,
    session,
)

from db import db

from models.models import*

from utils.auth_utils import role_required

staff = Blueprint(
    "staff",
    __name__,
    url_prefix="/staff"
)

def get_assigned_trek(trek_id):
    
    current_user_id = session.get("user_id")
    
    return Trek.query.filter_by(
        
        id=trek_id,
        
        assigned_staff_id = current_user_id
        
    ).first()
    
@staff.route("/dashboard")
@role_required(UserRole.STAFF)
def staff_dashboard():
    
    current_user_id = session.get("user_id")
    
    current_user = User.query.get(current_user_id)
    
    if not current_user:
        flash("Staff not found", "danger")
        return redirect(url_for("auth.login"))
    
    assigned_treks = (
        Trek.query
        .filter_by(assigned_staff_id = current_user_id)
        .order_by(Trek.start_date.asc())
        .all()
    )
    
    assigned_trek_data = []
    
    for trek in assigned_treks:
        
        participant_count = sum(
            1
            for booking in trek.bookings
            if booking.status == BookingStatus.BOOKED
        )
        
        assigned_trek_data.append({
            
            "id": trek.id,
            "name": trek.name,
            "destination": trek.destination,
            "difficulty": trek.difficulty.value,
            "duration": trek.duration,
            "start_date": trek.start_date.strftime("%d %b %Y"),
            "end_date": trek.end_date.strftime("%d %b %Y"),
            "total_slots": trek.total_slots,
            "available_slots": trek.available_slots,
            "participants": participant_count,                 
            "status": trek.status.value
        })
        
    stats = {
        
        "assigned_treks": len(assigned_trek_data),
        
        "participants": sum(
            trek["participants"]
            for trek in assigned_trek_data
        ),
        
        "ongoing_treks": sum(
            1
            for trek in assigned_trek_data
            if trek["status"] in ["Open", "Approved"]
        )
    }
    
    return render_template(
        
        "staff/dashboard.html",
        
        staff = current_user,
        
        stats=stats,
        
        assigned_treks=assigned_trek_data,
        
    )
    
    
@staff.route("/treks")
@role_required(UserRole.STAFF)
def list_assigned_treks():
    current_user_id = session.get("user_id")
    
    treks = (
        Trek.query
        .filter_by(assigned_staff_id = current_user_id)
        .order_by(Trek.start_date.asc())
        .all()
    )
    
    trek_data = []
    
    for trek in treks:
        participants_list = []
        participants_count = 0
        
        for booking in trek.bookings:
            if booking.status != BookingStatus.BOOKED:
                continue
            
            participants_count +=1
            participants_list.append({
                "id": booking.id,
                "name": booking.user.name,
                "email": booking.user.email,
                "mobile_number": booking.user.mobile_number,
                "booking_date": booking.booking_date.strftime("%d %b %Y"),
                "payment_status": booking.payment_status.value,
                "amount": str(booking.amount)
            })
            
        trek_data.append({
            "id": trek.id,
            "name": trek.name,
            "destination": trek.destination,
            "difficulty": trek.difficulty.value if trek.difficulty else None,
            "duration": trek.duration,
            "start_date": trek.start_date.strftime("%d %b %Y"),
            "end_date": trek.end_date.strftime("%d %b %Y"),
            "status": trek.status.value if trek.status else None,
            "participants": participants_count,
            "participants_list": participants_list,
            "available_slots": trek.available_slots,
            "total_slots": trek.total_slots
        })
        
    return render_template(
        "staff/treks.html",
        treks = trek_data    
    )
    

@staff.route("/participants")
@role_required(UserRole.STAFF)
def staff_participants():
    current_user_id = session.get("user_id")
    treks = (
        Trek.query
        .filter_by(assigned_staff_id=current_user_id)
        .order_by(Trek.start_date.asc())
        .all()
    )
    
    participant_rows = []
    total_participants = 0
    
    for trek in treks:
        for booking in trek.bookings:
            if booking.status != BookingStatus.BOOKED:
                continue
            
            total_participants +=1
            participant_rows.append({
                "trek_name": trek.name,
                "trek_id": trek.id,
                "name": booking.user.name,
                "email": booking.user.email,
                "mobile_number": booking.user.mobile_number,
                "booking_date": booking.booking_date.strftime("%d %b %Y"),
                "payment_status": booking.payment_status.value
            })
            
    return render_template(
        "staff/participants.html",
        participants = participant_rows,
        total_participants = total_participants,
        treks = treks
    )
    
    
@staff.route("/staff_profile", methods=["GET", "POST"])
@role_required(UserRole.STAFF)
def staff_profile():
    user_id = session.get("user_id")
    user = User.query.get_or_404(user_id)
    
    if request.method == "POST":
        data = request.form
        
        name = data["name"]
        email= data["email"]
        mobile_number = data["mobile_number"]
        
        if name:
            user.name = name
            
        if email and email != user.email:
            existing = User.query.filter(
                User.email == email,
                User.id != user.id
            ).first()
            if existing:
                flash("Email already exists.", "danger")
                return redirect(url_for("staff.staff_profile"))
            user.email = email
            
        if mobile_number:
            user.mobile_number = mobile_number
        
        db.session.commit()
        flash("Profile Updated Successfully.", "success")
        return redirect(url_for("staff.staff_profile"))
    
    return render_template(
        "staff/profile.html",
        staff=user
    )
    
    
@staff.route("/treks/<int:trek_id>/slots", methods=["POST"])
@role_required(UserRole.STAFF)
def update_trek_slots(trek_id):
    
    trek = get_assigned_trek(trek_id)
    
    if not trek:
        
        flash("Unauthorized", "danger")
        
        return redirect(url_for("staff.list_assigned_treks"))
    
    try:
        new_slots = int(request.form.get("available_slots"))

    except:
        flash("Invalid slot value.", "danger")
        
        return redirect(url_for("staff.trek_details", trek_id=trek_id))
    
    if new_slots < 0 or new_slots > trek.total_slots:
        
        flash("Available slots must be between 0 and total slota.", "danger")
        
        return redirect(url_for("staff.trek_details", trek_id=trek.id))
    
    trek.available_slots = new_slots
    
    db.session.commit()
    
    flash("slots updated successfully.", "success")
    return redirect(
        url_for(
            "staff.trek_details",
             trek_id=trek.id
        )
    )
    
    
@staff.route("/treks/<int:trek_id>/status", methods=["POST"])
@role_required(UserRole.STAFF)
def update_trek_status(trek_id):
    
    trek = get_assigned_trek(trek_id)
    
    if not trek:
        
        flash("Unauthorised", "danger")
        
        return redirect(url_for(
            "staff.list_assigned_treks"
        ))
        
    status = request.form.get("status")
    
    try:
        trek.status = TrekStatus(status)
    except (ValueError, TypeError):
        flash("Invalid status value.", "danger")
        return redirect(url_for("staff.list_assigned_treks"))

    db.session.commit()

    flash("Trek status updated successfully.", "success")
    return redirect(url_for("staff.trek_details", trek_id=trek_id))


@staff.route("/treks/<int:trek_id>/participants")
@role_required(UserRole.STAFF)
def trek_participants(trek_id):
    
    trek = get_assigned_trek(trek_id)
    
    if not trek:
        
        flash("Unauthorised", "danger")
        
        return redirect(
            url_for(
                "staff.list_assigned_treks"
            )
        )
    
    participant_data = []
    
    for booking in trek.bookings:
        
        if booking.status != BookingStatus.BOOKED:
            continue
        
        participant_data.append({
            
          "id": booking.id,

            "name": booking.user.name,

            "email": booking.user.email,

            "mobile_number": booking.user.mobile_number,

            "booking_date": booking.booking_date.strftime("%d %b %Y"),

            "payment_status": booking.payment_status.value,

            "amount": booking.amount
  
        })
        
    return render_template(
        
        "staff/participants.html",
        
        trek=trek,
        
        participants = participant_data
    )
    
    
@staff.route("/treks/<int:trek_id>")
@role_required(UserRole.STAFF)
def trek_details(trek_id):
    
    trek = get_assigned_trek(trek_id)
    
    if not trek:
        
        flash("You are not assigned to this trek.", "danger")
        
        return redirect(
            url_for("staff.list_assigned_treks")
        )
        
    participants = []
    
    for booking in trek.bookings:
        if booking.status != BookingStatus.BOOKED:
            continue
        
        participants.append({
          
            "id": booking.id,

            "name": booking.user.name,

            "email": booking.user.email,

            "mobile_number": booking.user.mobile_number,

            "booking_date": booking.booking_date.strftime("%d %b %Y"),

            "payment_status": booking.payment_status.value,

            "amount": booking.amount
  
        })
        
    trek_data = {
        
        "id": trek.id,

        "name": trek.name,

        "destination": trek.destination,

        "difficulty": trek.difficulty.value,

        "duration": trek.duration,

        "start_date": trek.start_date.strftime("%d %b %Y"),

        "end_date": trek.end_date.strftime("%d %b %Y"),

        "total_slots": trek.total_slots,

        "available_slots": trek.available_slots,

        "participants_count": len(participants),

        "status": trek.status.value,

        "description": trek.description,

        "participants": participants

    }
    
    return render_template(
        "staff/trek_details.html",
        trek = trek_data
    )