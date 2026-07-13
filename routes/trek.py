from flask import (
    Blueprint, 
    render_template, 
    request,
    redirect,
    url_for,
    flash,
    session
)
from utils.auth_utils import login_required, role_required

from models.models import *
from datetime import datetime

from db import db


user = Blueprint(
    "user",
    __name__,
    url_prefix = "/user"
)

@user.route("/dashboard")
@role_required(UserRole.TREKKER)
def user_dashboard():
    
    user_id = session.get("user_id")
    
    user = User.query.get_or_404(user_id)
    
    bookings = (
        Booking.query
        .filter_by(user_id = user_id)
        .order_by(Booking.booking_date.desc())
        .all()
    )
    
    open_treks = Trek.query.filter_by(status=TrekStatus.OPEN).all()
    
    stats = {
        
        "total_bookings": len(bookings),
        
        "active_bookings": sum(
            1
            for booking in bookings
            if booking.status == BookingStatus.BOOKED
        ),
        
        "upcoming_treks": len([
            trek
            for trek in open_treks
            if trek.start_date >= datetime.utcnow().date()
        ])
        
    }
    
    return render_template(
        
        "user/dashboard.html",
        
        user=user,
        
        stats=stats,
        
        recent_bookings=bookings,
        
        available_treks = (
            Trek.query
            .filter(
                Trek.status.in_(
                    [TrekStatus.OPEN, TrekStatus.APPROVED]
                )
            )
            .order_by(Trek.start_date.asc())
            .all()
        )
    )
    
    
    
@user.route("/profile", methods=["GET","POST"])
@role_required(UserRole.TREKKER)
def user_profile():
    
    user_id = session.get("user_id")
    
    user = User.query.get_or_404(user_id)
    
    if request.method == "POST":
        
        name = request.form.get("name")
        email = request.form.get("email")
        phone = request.form.get("phone")
        
        if name:
            user.name = name
        
        if email:
            
            existing = User.query.filter(
                
                User.email == email,
                
                User.id != user.id
            ).first()
            
            
            if existing:
                
                flash(
                    "Email already exists.",
                    "danger"
                )
                
                return redirect(
                    url_for("user.user_profile")
                )
            
            user.email = email
        
        if phone:
            user.mobile_number = phone
        
        db.session.commit()
        
        flash(
            "Profile Updated Successfully.",
            "success"
        )
        
        return redirect(
            url_for("user.user_profile")
        )
    
    return render_template(
        "user/profile.html",
        user = user
    )
        
        

@user.route("/treks")
@role_required(UserRole.TREKKER)
def list_treks():
    
    query = Trek.query.filter(
        
        Trek.status.in_(
            [TrekStatus.OPEN, TrekStatus.APPROVED]
        )
    )
    
    
    difficulty = request.args.get("difficulty")
    destination = request.args.get("destination")
    duration = request.args.get("duration")
    search = request.args.get("search")
    
    if difficulty:
        
        query = query.filter(
            Trek.difficulty == TrekDifficulty(difficulty)
        )
        
    if destination:
        
        query = query.filter(
            Trek.destination.ilike(f"%{destination}%")
        )
        
    if duration:

        query = query.filter(
            Trek.duration <= int(duration)
        )

    if search:

        query = query.filter(
            Trek.name.ilike(f"%{search}%")
        )

    treks = query.order_by(
        Trek.start_date.asc()
    ).all()

    return render_template(

        "user/treks.html",

        treks=treks

    )
    
   
@user.route("/treks/<int:trek_id>")
@role_required(UserRole.TREKKER)
def trek_details(trek_id):
    
    trek = Trek.query.filter(
        
        Trek.id == trek_id,
        
        Trek.status.in_(

            [TrekStatus.OPEN, TrekStatus.APPROVED]

        )
    ).first_or_404()
    
    return render_template(
        
        "user/trek_details.html",
        
        trek = trek
    )
    

@user.route("/bookings")
@role_required(UserRole.TREKKER)
def user_bookings():
    
    user_id = session.get("user_id")

    bookings = (

        Booking.query

        .filter_by(user_id=user_id)

        .order_by(
            Booking.booking_date.desc()
        )

        .all()

    )

    return render_template(

        "user/bookings.html",

        bookings=bookings

    )


@user.route("/bookings/create", methods=["POST"])
@role_required(UserRole.TREKKER)
def create_booking():
    
    user_id = session.get("user_id")

    trek_id = int(request.form.get("trek_id"))

    trek = Trek.query.get_or_404(trek_id)

    if trek.status not in [

        TrekStatus.OPEN,

        TrekStatus.APPROVED

    ]:

        flash(
            "Booking is closed.",
            "danger"
        )

        return redirect(
            url_for(
                "user.trek_details",
                trek_id=trek.id
            )
        )
        
    if trek.available_slots <= 0:

        flash(
            "No slots available.",
            "danger"
        )

        return redirect(
            url_for(
                "user.trek_details",
                trek_id=trek.id
            )
        )

    existing = Booking.query.filter_by(
    user_id=user_id,
    trek_id=trek.id
).first()

    if existing:

        if existing.status == BookingStatus.BOOKED:
            flash("You have already booked this trek.", "warning")
            return redirect(url_for("user.trek_details", trek_id=trek.id))

        elif existing.status == BookingStatus.CANCELLED:
            existing.status = BookingStatus.BOOKED
            existing.payment_status = PaymentStatus.PENDING
            existing.booking_date = datetime.utcnow()

            trek.available_slots -= 1
            db.session.commit()

            flash("Booking reactivated successfully.", "success")
            return redirect(url_for("user.user_bookings"))

        elif existing.status == BookingStatus.COMPLETED:
            flash("You have already completed this trek.", "warning")
            return redirect(url_for("user.user_bookings"))

    booking = Booking(

        user_id=user_id,

        trek_id=trek.id,

        amount=trek.price,

        status=BookingStatus.BOOKED,

        payment_status=PaymentStatus.PENDING

    )

    trek.available_slots -= 1

    db.session.add(booking)

    db.session.commit()

    flash(
        "Booking successful.",
        "success"
    )

    return redirect(
        url_for("user.user_bookings")
    )


 
@user.route("/user_bookings/<int:booking_id>/cancel", methods=["POST"])
@role_required(UserRole.TREKKER)
def cancel_booking(booking_id):
    
    user_id = session.get("user_id")
    
    booking = Booking.query.filter_by(
        
        id = booking_id,
        
        user_id = user_id 
    ).first_or_404()
    
    if booking.status != BookingStatus.BOOKED:
        
        flash(
            "Booking cannot be cancelled.",
            "danger"
        )
        
        return redirect(
            url_for("user.user_bookings")
        )
        
    booking.status = BookingStatus.CANCELLED

    booking.cancelled_at = datetime.utcnow()

    booking.cancellation_reason = request.form.get("reason")

    booking.trek.available_slots += 1

    db.session.commit()

    flash(
        "Booking cancelled successfully.",
        "success"
    )

    return redirect(
        url_for("user.user_bookings")
    )



@user.route("/history")
@role_required(UserRole.TREKKER)
def user_history():
    user_id = session.get("user_id")

    completed_bookings = (
        Booking.query
        .filter(
            Booking.user_id == user_id,
            Booking.status == BookingStatus.COMPLETED
        )
        .order_by(Booking.booking_date.desc())
        .all()
    )

    history_data=[]
    for booking in completed_bookings:
        
        history_data.append({
            "id": booking.id,
            "name": booking.trek.name,
            "booking_date": booking.booking_date,
            "trek_dates": (
                f"{booking.trek.start_date.strftime('%d %b')} - "
                f"{booking.trek.end_date.strftime('%d %b %Y')}"
            ),
            "completed_date": (
                booking.updated_at.strftime('%d %b %Y')
                if booking.updated_at
                else booking.booking_date.strftime('%d %b %Y')
            ),
            "amount": booking.amount,
            "payment_status": booking.payment_status.value,
            "status": booking.status.value
        })



    if not history_data:
        history_data = [
        {
            "name": "Kedarkantha Trek",
            "booking_date": "10 Jan 2026",
            "trek_dates": "15 Jan - 20 Jan 2026",
            "completed_date": "20 Jan 2026",
            "amount": 8500,
            "payment_status": "PAID"
        },
        {
            "name": "Roopkund Trek",
            "booking_date": "05 Apr 2026",
            "trek_dates": "10 Apr - 16 Apr 2026",
            "completed_date": "16 Apr 2026",
            "amount": 12000,
            "payment_status": "PAID"
        },
        {
            "name": "Kuari Pass Trek",
            "booking_date": "01 May 2026",
            "trek_dates": "05 May - 11 May 2026",
            "completed_date": "11 May 2026",
            "amount": 9500,
            "payment_status": "PAID"
        },
        {
            "name": "Hampta Pass Trek",
            "booking_date": "12 Jun 2026",
            "trek_dates": "18 Jun - 23 Jun 2026",
            "completed_date": "23 Jun 2026",
            "amount": 11000,
            "payment_status": "PAID"
        },
        {
            "name": "Valley of Flowers Trek",
            "booking_date": "01 Jul 2026",
            "trek_dates": "08 Jul - 13 Jul 2026",
            "completed_date": "13 Jul 2026",
            "amount": 7800,
            "payment_status": "PAID"
        },
        {
            "name": "Tarsar Marsar Trek",
            "booking_date": "28 Jul 2026",
            "trek_dates": "03 Aug - 09 Aug 2026",
            "completed_date": "09 Aug 2026",
            "amount": 14500,
            "payment_status": "PAID"
        },
        {
            "name": "Goechala Trek",
            "booking_date": "25 Aug 2026",
            "trek_dates": "01 Sep - 08 Sep 2026",
            "completed_date": "08 Sep 2026",
            "amount": 16000,
            "payment_status": "PAID"
        },
        {
            "name": "Sandakphu Trek",
            "booking_date": "05 Oct 2026",
            "trek_dates": "12 Oct - 17 Oct 2026",
            "completed_date": "17 Oct 2026",
            "amount": 9800,
            "payment_status": "PAID"
        }
    ]

    return render_template(
        "user/history.html",
        bookings=history_data
    )

