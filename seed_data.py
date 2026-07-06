from db import db
from models.models import *
from werkzeug.security import generate_password_hash
from datetime import date


def seed_users():
    admin = User.query.filter_by(email="admin@trek.com").first()
    if not admin:
        admin = User(
            name = "Admin Trek",
            email = "admin@trek.com",
            password_hash = generate_password_hash("admin123"),
            role = UserRole.ADMIN,
            mobile_number = "1234567895"
        )
        db.session.add(admin)
        
    
    staff = User.query.filter_by(email="staff@trek.com").first()
    if not staff:
        staff = User(
            name = "Staff Trek",
            email = "staff@trek.com",
            password_hash = generate_password_hash("staff123"),
            role = UserRole.STAFF,
            mobile_number = "1234567896"
        )
        db.session.add(staff)
    
    
    trekker = User.query.filter_by(email = "user@trek.com").first()
    if not trekker:
        trekker = User(
            name = "User Trek",
            email = "user@trek.com",
            password_hash = generate_password_hash("user123"),
            role = UserRole.TREKKER,
            mobile_number = "1234567897"
            
        )
        db.session.add(trekker)
    
    
    db.session.commit()
    
    
    
def seed_staff():
    staff = User.query.filter_by(email="staff@trek.com").first()
    if staff and not staff.profile:
        db.session.add(
            StaffProfile(
                user_id = staff.id,
                experience_years = 5,
                address = "123 Main St, Maharastra, India",
                contact_number = "1234567890",
                status = True,
                is_approved = True,
                joining_date = date(2020, 1, 15),
                designation = "Senior Trek Guide",
                description = "Experienced Trek Guide Passionate and experienced trek guide with extensive knowledge of mountain trails, wilderness navigation, and outdoor safety. Skilled in leading groups of all experience levels through challenging terrains while ensuring a safe, enjoyable, and memorable trekking experience. Proficient in route planning, risk assessment, first aid, and emergency response. Strong communication and leadership skills enable me to educate trekkers about local culture, wildlife, and environmental conservation while fostering teamwork and confidence on every adventure. Dedicated to delivering exceptional customer experiences through professionalism, reliability, and a deep love for the outdoors."
            )
        )
        db.session.commit()


def seed_treks():
    staff = User.query.filter_by(email = "staff@trek.com").first()
    
    trek = Trek.query.filter_by(name = "Mount Fuji Trek").first()
    
    if not trek and staff:
        db.session.add(Trek(
            name = "Mount Fuji Trek",
            destination = "Tokyo",
            difficulty = TrekDifficulty.MODERATE,
            duration = 5,
            total_slots = 50,
            available_slots = 30,
            price = 100000,
            description = "Beautiful and very ashtoning view",
            image_url = "https://images.unsplash.com/photo-1464822759023-fed622ff2c3b",
            start_date = date(2026,7,15),
            end_date = date(2026,8,10),
            status = TrekStatus.APPROVED,
            assigned_staff_id = staff.id
        ))
        db.session.commit()
        
        
def seed_bookings():
    trekker = User.query.filter_by(email = "user@trek.com").first()
    trek = Trek.query.filter_by(name = "Mount Fuji Trek").first()
    
    if trekker and trek:
        booking = Booking.query.filter_by(
            user_id = trekker.id,
            trek_id = trek.id
        ).first()
        
        if not booking:
            booking_data = Booking(
                user_id = trekker.id,
                trek_id = trek.id,
                status = BookingStatus.BOOKED,
                payment_status = PaymentStatus.PAID,
                amount = 100000  
            )
            db.session.add(booking_data)
            db.session.commit()

        
from app import app

with app.app_context():
    seed_users()
    seed_staff()
    seed_treks()
    seed_bookings()

print("Seeding complete!")