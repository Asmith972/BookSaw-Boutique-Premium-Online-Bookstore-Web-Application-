"""
Booksaw Boutique Script: models.py
Auxiliary script or logic module.
"""
from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from datetime import datetime, timezone

db = SQLAlchemy()

def get_utc_now() -> datetime:
    """Returns the current UTC time, used as the default for timestamps."""
    return datetime.now(timezone.utc)

class User(UserMixin, db.Model):
    """
    Represents a registered user in the boutique.
    Inherits from UserMixin to integrate with Flask-Login.
    """
    __tablename__ = 'user'
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(150), unique=True, nullable=False) # Unique username for login
    password = db.Column(db.String(255), nullable=False) # Hashed password
    email = db.Column(db.String(150), unique=True, nullable=False) # Unique email for contact/OTP
    phone_number = db.Column(db.String(20), nullable=True)
    shipping_address = db.Column(db.Text, nullable=True)
    profile_picture = db.Column(db.String(255), nullable=True) # URL or path to profile avatar
    vip_points = db.Column(db.Integer, default=0) # Accumulates to determine VIP Tier
    vip_tier = db.Column(db.String(50), default='Bronze Reader')
    email_verified = db.Column(db.Boolean, default=False)
    otp_code = db.Column(db.String(10), nullable=True) # Used for 2FA or email validation
    otp_expiry = db.Column(db.DateTime, nullable=True)
    supabase_id = db.Column(db.String(255), unique=True, nullable=True) # External mapping ID
    created_at = db.Column(db.DateTime, default=get_utc_now)

    # Relationships mapping a user to their specific entities
    carts = db.relationship('CartItem', backref='user', lazy=True)
    orders = db.relationship('Order', backref='user', lazy=True)
    wishlist = db.relationship('Wishlist', backref='user', lazy=True)

class Book(db.Model):
    """
    Represents a discoverable book in the catalog.
    Includes metadata like pricing, flags for UI presentation, and detailed 'DNA Stats'.
    """
    __tablename__ = 'book'
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(255), nullable=False)
    author = db.Column(db.String(150), nullable=False)
    description = db.Column(db.Text, nullable=True)
    price = db.Column(db.Float, nullable=False) # Current selling price
    previous_price = db.Column(db.Float, nullable=True) # Used to show discounted amount
    image_path = db.Column(db.String(255), nullable=False) # Cover art URL/path
    category = db.Column(db.String(100), nullable=False) # e.g., 'Business', 'Technology', etc.
    
    # Flags used to determine where the book appears on the homepage
    is_featured = db.Column(db.Boolean, default=False)
    is_popular = db.Column(db.Boolean, default=False)
    has_offer = db.Column(db.Boolean, default=False)

    # Relationships to user actions mapping
    carts = db.relationship('CartItem', backref='book', lazy=True)
    wishlisted_by = db.relationship('Wishlist', backref='book', lazy=True)
    reviews = db.relationship('Review', backref='book', lazy=True)

    # DNA Stats: Extra metadata displayed in detailed views
    pages = db.Column(db.Integer, default=300)
    format = db.Column(db.String(50), default='Hardcover') # Hardcover, E-book, Paperback
    reading_time = db.Column(db.Integer, default=5) # Estimated reading time in hours
    rating = db.Column(db.Float, default=4.5) # Average core rating
    review_count = db.Column(db.Integer, default=0) # Total volume of reviews
    language = db.Column(db.String(50), default='English')
    edition = db.Column(db.String(50), default='First Edition')

class Review(db.Model):
    """
    A user's review for a specific book containing a comment and a 1-5 rating.
    """
    __tablename__ = 'review'
    id = db.Column(db.Integer, primary_key=True)
    book_id = db.Column(db.Integer, db.ForeignKey('book.id'), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    rating = db.Column(db.Integer, nullable=False) # 1 to 5 scale
    comment = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, default=get_utc_now)
    
    user_name = db.Column(db.String(150), nullable=True) # Cached name to prevent extra table joins for speed

class CartItem(db.Model):
    """
    Represents an item queued for purchase in a user's shopping cart.
    Links exactly one User to exactly one Book, with an associated quantity.
    """
    __tablename__ = 'cart_item'
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    book_id = db.Column(db.Integer, db.ForeignKey('book.id'), nullable=False)
    quantity = db.Column(db.Integer, default=1, nullable=False)

class Order(db.Model):
    """
    Represents a finalized transaction placed by a User.
    Contains overall order metadata including total cost and status.
    """
    __tablename__ = 'orders'
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    total_amount = db.Column(db.Float, nullable=False) # Summit of all nested OrderItems
    status = db.Column(db.String(50), default='Pending') # Lifecycle: Pending, Processing, Shipped, Delivered, Cancelled
    payment_method = db.Column(db.String(50), default='UPI')
    shipping_address = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, default=get_utc_now)
    
    # 1 Order -> Many OrderItems mapping
    items = db.relationship('OrderItem', backref='order', lazy=True)

class OrderItem(db.Model):
    """
    Represents a snapshot of a single book within a finished Order.
    Preserves the 'price_at_purchase' independent of the Book's current price.
    """
    __tablename__ = 'order_item'
    id = db.Column(db.Integer, primary_key=True)
    order_id = db.Column(db.Integer, db.ForeignKey('orders.id'), nullable=False)
    book_id = db.Column(db.Integer, db.ForeignKey('book.id'), nullable=False)
    quantity = db.Column(db.Integer, nullable=False)
    price_at_purchase = db.Column(db.Float, nullable=False) # Locked price at the time of transaction
    
    book = db.relationship('Book', backref='order_items', lazy=True)

class Wishlist(db.Model):
    """
    A linking table representing a User 'favoriting' a Book for later consideration.
    """
    __tablename__ = 'wishlist'
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    book_id = db.Column(db.Integer, db.ForeignKey('book.id'), nullable=False)
    created_at = db.Column(db.DateTime, default=get_utc_now)
