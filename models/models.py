from db import db
from datetime import UTC, datetime
from enum import Enum
from werkzeug.security import check_password_hash,generate_password_hash

class UserRole(str, Enum):
    ADMIN = "admin"
    STAFF = "staff"
    TREKKER = "trekker"
    
class TrekDifficulty(str,Enum):
    EASY = "easy"
    MODERATE = "moderate"
    HARD = "hard"
    
class TrekStatus(str,Enum):
    PENDING = "Pending"
    APPROVED = "Approved"
    OPEN = "Open"
    CLOSED = "Closed"
    COMPLETED = "Completed"
    
class BookingStatus(str,Enum):
    BOOKED = "Booked"
    CANCELLED = "Cancelled"
    COMPLETED = "Completed"
    
class PaymentStatus(str,Enum):
    PENDING = "Pending"
    PAID = "Paid"
    FAILED = "Failed"
    REFUNDED = "Refunded"
    
class StaffStatus(str, Enum):
    ACTIVE = "Active"
    INACTIVE = "Inactive"
    BLACKLISTED = "Blacklisted"
    
class ExportStatus(str, Enum):
    PENDING = "Pending"
    PROCESSING = "Processing"
    COMPLETED = "Completed"
    FAILED = "Failed"
    
class NotificationType(str, Enum):
    REMINDER = "Reminder"
    BOOKING = "Booking"
    REPORT = "Report"
    EXPORT = "Export"

class ReportType(str, Enum):
    MONTHLY = "Monthly"
    ANALYTICS = "Analytics"

class ReportStatus(str, Enum):
    PENDING = "Pending"
    COMPLETED = "Completed"
    FAILED = "Failed"

class TimestampMixin:

    created_at = db.Column(
        db.DateTime,
        default=datetime.now(UTC)
    )

    updated_at = db.Column(
        db.DateTime,
        default=datetime.now(UTC),
        onupdate=datetime.now(UTC)
    )

class BaseModel(db.Model, TimestampMixin):
    __abstract__ = True
    
    id = db.Column(
        db.Integer,
        primary_key=True,
        autoincrement=True
    )
    
class User(BaseModel):
    
    __tablename__ = "users"
    
    name = db.Column(
        db.String(100),
        nullable = False
    )
    
    email = db.Column(
        db.String(100),
        unique = True,
        nullable = False
    )
    
    password_hash = db.Column(
        db.String(255),
        nullable = False
    )
    
    mobile_number = db.Column(
    db.String(20),
        unique = True,
        nullable = False
    )
    
    role = db.Column(
        db.Enum(UserRole),
        nullable = False,
        default = UserRole.TREKKER
    )
    
    is_active = db.Column(
        db.Boolean,
        default= True
    )
    
    blacklisted_reason = db.Column(
        db.String(255),
        nullable = True
    )
    
    bookings = db.relationship(
        "Booking",
        back_populates = "user",
        foreign_keys = "Booking.user_id",
        cascade = "all, delete-orphan",
        lazy = True
    )
    
    treks = db.relationship(
        "Trek",
        back_populates = "staff",
        foreign_keys = "Trek.assigned_staff_id"
    )
    
    profile = db.relationship(
        "StaffProfile",
        uselist=False,
        back_populates="user",
        cascade="all, delete-orphan"
    )

    notifications = db.relationship(
        "Notification",
        back_populates="user",
        cascade="all, delete-orphan"
    )
    
    export_jobs = db.relationship(
    "ExportJob",
    back_populates="user",
    cascade="all, delete-orphan"
    )
    
    reviews = db.relationship(
    "TrekReview",
    back_populates="user",
    cascade="all, delete-orphan"
    )
    def is_admin(self):
        return self.role == UserRole.ADMIN


    def is_staff(self):
       return self.role == UserRole.STAFF


    def is_trekker(self):
        return self.role == UserRole.TREKKER
    
    def check_password(self, password):
        return check_password_hash(self.password_hash, password)
    def set_password(self, password):
        self.password_hash = generate_password_hash(password) 


class StaffProfile(BaseModel):
    __tablename__ = "staff_profiles"
    
    user_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id"),
        unique=True,
        nullable=False
    )
    
    user = db.relationship(
    "User",
    back_populates="profile",
    single_parent=True
    )
    
    experience_years = db.Column(
        db.Integer,
        nullable = False
    )
    
    address = db.Column(
        db.String(255),
    )
    
    contact_number = db.Column(
        db.String(20),  
    )
    
    status = db.Column(
        db.Boolean,
        nullable = False,
        default = False
    )
    
    is_approved = db.Column(
        db.Boolean, 
        default = False,
        nullable = False
    )
    
    joining_date = db.Column(
        db.DateTime,
        default=datetime.now(UTC)
        
    )
    
    designation = db.Column(
        db.String(100)
    )
    
    description = db.Column(
        db.String(255)
    )
    
class Trek(BaseModel):
    __tablename__ = "treks"
    
    name = db.Column(
        db.String(100),
        nullable = False
    )
    
    destination = db.Column(
        db.String(100),
        nullable = False
    )
    
    difficulty = db.Column(
        db.Enum(TrekDifficulty),
        nullable = False
    )
    
    duration = db.Column(
        db.Integer,
        nullable = False
    )
    
    total_slots = db.Column(
        db.Integer,
        nullable = False
    )
    
    available_slots = db.Column(
        db.Integer,
        nullable = False
    )
    
    
    price = db.Column(
        db.Numeric(10,2),
        default = 0.00
    )
    
    description = db.Column(
        db.Text
    )
    
    image_url = db.Column(
        db.String(500),
        default = "https://images.unsplash.com/photo-1464822759023-fed622ff2c3b"
    )
    
    start_date = db.Column(
        db.Date,
        nullable = False
    )
    
    end_date = db.Column(
    db.Date,
    nullable=False
    )
    
    status = db.Column(
        db.Enum(TrekStatus),
        default = TrekStatus.PENDING,
        nullable = False
    )
    
    assigned_staff_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id"),
        nullable = True
    )
    
    staff = db.relationship(
        "User",
        back_populates="treks",
        foreign_keys=[assigned_staff_id]
    )
    
    bookings = db.relationship(
        "Booking",
        back_populates="trek",
        cascade="all, delete-orphan"
    )
    
    reviews = db.relationship(
        "TrekReview",
        back_populates = "trek",
        cascade = "all, delete-orphan"
    )
    
    __table_args__ = (
        db.CheckConstraint(
            'available_slots <= total_slots',
            name = "slots_validation"
        ),
        db.CheckConstraint(
            'price>= 0',
            name = "price_validation"
        ),
        db.CheckConstraint(
            'end_date >= start_date',
            name = "date_validation"
        )
    )
    
    @property
    def booked_slots(self):
        return len(
            [
                b
                for b in self.bookings
                if b.status == BookingStatus.BOOKED
            ]
        )
        

class Booking(BaseModel):
    
    __tablename__ = "bookings"
    
    user_id = db.Column(
    db.Integer,
    db.ForeignKey("users.id"),
    nullable=False
)
    
    trek_id = db.Column(
        db.Integer,
        db.ForeignKey("treks.id"),
        nullable = False
    )
    
    booking_date = db.Column(
        db.DateTime,
        default = datetime.now(UTC),
        nullable = False
    )
    
    status = db.Column(
        db.Enum(BookingStatus),
        default = BookingStatus.BOOKED,
        nullable = False
    )
    
    payment_status = db.Column(
        db.Enum(PaymentStatus),
        default = PaymentStatus.PENDING,
        nullable = False
    )
    
    amount = db.Column(
        db.Numeric(10,2),
        nullable = False
    )
    
    user = db.relationship(
        "User",
        back_populates="bookings",
        foreign_keys=[user_id]
    )
    cancelled_at = db.Column(
        db.DateTime,
        nullable=True
    )
    cancellation_reason = db.Column(
        db.String(255),
    )
    
    trek = db.relationship(
        "Trek",
        back_populates = "bookings",  
    )
    __table_args__ = (
        db.UniqueConstraint(
            'user_id',
            'trek_id',
            name = "unique_booking_per_user_per_trek"
        ),
    )
    
class TrekReview(BaseModel):
    
    __tablename__ = "trek_reviews"
    
    user_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id"),
        nullable = False
    )
    
    trek_id = db.Column(
        db.Integer,
        db.ForeignKey("treks.id"),
        nullable = False
    )
    
    rating = db.Column(
        db.Integer,
        nullable = False
    )
    
    comment = db.Column(
        db.Text,
        nullable = True
    )
    
    user = db.relationship(
        "User",
        back_populates="reviews",
    )
    
    trek = db.relationship(
        "Trek",
        back_populates="reviews"
    )
    
    __table_args__ = (
        db.UniqueConstraint(
            'user_id',
            'trek_id',
            name = "unique_review_per_user_per_trek"
        ),
        db.CheckConstraint(
            'rating >= 1 AND rating <= 5',
            name = "rating_validation"
        )
    )
    

class ExportJob(BaseModel):
    
    __tablename__ = "export_jobs"
    
    user_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id"),
        nullable = False
    )
    
    file_path = db.Column(
        db.String(255)
    )
    
    status = db.Column(
        db.Enum(ExportStatus),
        default = ExportStatus.PENDING,
        nullable  = False
    )
    
    completed_at = db.Column(
        db.DateTime
    )
    
    download_url = db.Column(
        db.String(255)
    )
    
    user = db.relationship(
        "User",
        back_populates = "export_jobs"
    )
    

class Notification(BaseModel):
    
    __tablename__ = "notifications"
    
    user_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id"),
        nullable = False
    )
    
    message = db.Column(
        db.Text,
        nullable = False
    )
    
    is_read = db.Column(
        db.Boolean,
        default = False
    )
    
    type = db.Column(
        db.Enum(NotificationType),
        nullable = False,
        default = NotificationType.BOOKING
    )
    
    user = db.relationship(
        "User",
        back_populates = "notifications"
    )
    

class Report(BaseModel):
    
    __tablename__ = "report_logs"
    
    type = db.Column(
        db.Enum(ReportType),
        nullable = False
    )
    
    generated_at = db.Column(
        db.DateTime,
        default = datetime.now(UTC)
    )
    
    file_path = db.Column(
        db.String(255)
    )
    
    status = db.Column(
        db.Enum(ReportStatus),
        default = ReportStatus.COMPLETED,
        nullable = False
    )