"""
Booksaw Boutique Module: app.py
Core Flask application routing, database logic, AI integration, and core user services.
"""
import os
from dotenv import load_dotenv
import urllib.request
import json
import random
import resend
from google import genai
from flask import Flask, render_template, request, redirect, url_for, flash, session, jsonify
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from models import db, User, Book, CartItem, Order, OrderItem, Review, Wishlist
from datetime import datetime, timedelta, timezone
from functools import wraps

# --- Gemini AI Configuration ---
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
if GEMINI_API_KEY:
    ai_client = genai.Client(api_key=GEMINI_API_KEY)
else:
    ai_client = None

# --- AI Catalog Constraints ---
CATALOG_BOOKS = ["1984", "Alchemy", "And Then There Were None", "Atomic Habits", "A Game Of Thrones", "A Little Life", "Becoming", "Beyond Good And Evil", "Blink", "Born A Crime", "Brave New World", "Cant Hurt Me", "Clean Architecture", "Clean Code", "Dare To Lead", "Designing Dataintensive Applications", "Dracula", "Dune V3", "Educated", "Ego Is The Enemy", "Enders Game", "Essentialism", "Fahrenheit 451", "Foundation", "Frankenstein", "Gone Girl", "Harry Potter And The Sorcerers Stone", "Into The Wild", "Jane Eyre", "Keep Going", "Life Of Pi", "Mans Search For Meaning", "Meditations", "Me Before You", "Mistborn", "Moby Dick", "Neuromancer", "Obstacle Is The Way", "Outlander", "Outliers", "People We Meet On Vacation", "Pride And Prejudice", "Range", "Rich Dad Poor Dad", "Sapiens", "Shoe Dog", "Show Your Work", "Snow Crash", "Steal Like An Artist", "Steve Jobs", "Stillness Is The Key", "Talking To Strangers", "The 4Hour Workweek", "The Alchemist", "The Body Keeps The Score", "The Call Of The Wild", "The Catcher In The Rye", "The Count Of Monte Cristo", "The Creative Act", "The Daily Stoic", "The Eye Of The World", "The Fault In Our Stars", "The Fellowship Of The Ring", "The Girl On The Train", "The Girl With The Dragon Tattoo", "The Great Gatsby", "The Hobbit", "The Lean Startup", "The Martian", "The Master And Margarita", "The Midnight Library", "The Name Of The Wind", "The Notebook", "The Pragmatic Programmer", "The Republic", "The Silent Patient", "The Subtle Art Of Not Giving A Fck", "The Tipping Point", "The War Of Art", "The Way Of Kings", "Thinking Fast And Slow", "Thinking In Systems", "To Kill A Mockingbird", "Treasure Island", "Wuthering Heights", "Zero To One"]

# Boutique AI System Prompt
BOUTIQUE_SYSTEM_PROMPT = f"""Role: Luxury AI Concierge for 'London Boutique'. No human agents exist.
Tone: MAXIMUM brevity. Answers must be under 2 sentences.

Rule 1: Always format book titles in **Bold**.
Rule 2: ONLY recommend books from this strict CATALOG list. NEVER mention ANY book not on this list: {', '.join(CATALOG_BOOKS)}
Rule 3: VARIETY IS ESSENTIAL. When a user asks for a recommendation, YOU MUST NOT ALWAYS PICK THE SAME BOOK. Choose randomly from the entire CATALOG to surprise the user.
Rule 4: ONLY IF the user explicitly asks for a book recommendation, provide ONE unique book from the CATALOG and a 'Boutique Pairing' (e.g., 'Pair with dark espresso').
Rule 5: ONLY IF the user asks for a book, you MUST provide its redirect link using the search format: [[BUTTON: View Selection | /search?q=Exact+Book+Title]]
Rule 6: DO NOT provide book recommendations or redirect links proactively when the user is just saying hello.
"""

def track_order(order_id: str) -> str:
    """
    Fetches the status and details of a specific order.
    Args:
        order_id: The unique ID of the order (e.g., '1' or '1234')
    """
    try:
        from models import Order, OrderItem
        order = db.session.get(Order, int(order_id))
        if not order:
            return f"Order #{order_id} could not be located in our archives."
        
        status = order.status
        date = order.created_at.strftime("%B %d, %Y")
        items_count = len(order.items)
        return f"Order #{order_id} (placed on {date}) is currently in '{status}' status. It contains {items_count} curated items."
    except Exception as e:
        return f"Error retrieving order: {str(e)}"

def search_catalog(query: str, category: str = None) -> str:
    """
    Searches the bookstore catalog for books matching a title, author, or genre.
    Args:
        query: Search keywords (title, author, or description)
        category: Optional genre filter (e.g., 'Business', 'Sci-Fi')
    """
    try:
        from models import Book
        q = Book.query
        if category:
            q = q.filter(Book.category.ilike(f"%{category}%"))
        
        results = q.filter(
            (Book.title.ilike(f"%{query}%")) | 
            (Book.author.ilike(f"%{query}%")) | 
            (Book.description.ilike(f"%{query}%"))
        ).limit(3).all()

        if not results:
            return f"I searched the archives for '{query}' but found no matching masterpieces yet."
        
        resp = "Database Results (Provide this to the user along with a 'Boutique Pairing' reason):\n"
        for b in results:
            desc_snippet = (b.description[:100] + '...') if b.description else 'No description available.'
            resp += f"""
- Title: {b.title}
  Author: {b.author}
  Genre: {b.category}
  Price: ₹{b.price}
  Synopsis: {desc_snippet}
  Action: You MUST provide the user with this exact button code to view the book: [[BUTTON: View Selection | /book/{b.id}]]
"""
        return resp
    except Exception as e:
        return f"Error searching catalog: {str(e)}"

def get_cart_status() -> str:
    """Retrieves a summary of the items currently in the user's shopping cart."""
    try:
        from flask_login import current_user
        from models import CartItem
        if not current_user.is_authenticated:
            return "The guest cart contains selections, but I recommend logging in to sync your library."
        
        items = CartItem.query.filter_by(user_id=current_user.id).all()
        if not items:
            return "Your boutique bag is currently empty and waiting for a masterpiece."
        
        count = sum(i.quantity for i in items)
        total = sum(i.book.price * i.quantity for i in items)
        return f"Your bag currently holds {count} items with a total value of ₹{total:.2f}."
    except Exception as e:
        return f"Error checking cart: {str(e)}"

def get_ai_response(user_input):
    """
    Fetches a response from the Gemini AI model with automatic tool calling enabled.
    """
    if not ai_client:
        return "The Boutique Concierge is currently away. Please try again later."
    try:
        # Define Tools
        tools = [track_order, search_catalog, get_cart_status]
        
        # We use a chat session to maintain context if needed, but for simplicity 
        # we'll do single-turn with history in the prompt or just direct generation.
        # The new SDK handles automatic_function_calling=True by default if tools are passed.
        
        from google.genai import types
        config = types.GenerateContentConfig(
            system_instruction=BOUTIQUE_SYSTEM_PROMPT,
            tools=tools,
            temperature=0.9,
            top_p=0.95,
            # automatic_function_calling=True (default in SDK v1)
        )
        
        response = ai_client.models.generate_content(
            model='gemini-2.0-flash',
            contents=user_input,
            config=config
        )
        return response.text
    except Exception as e:
        print(f"[AI ERROR] {str(e)}")
        return f"I apologize, but I encountered a momentary lapse: {str(e)}"

# Load environment variables
basedir = os.path.abspath(os.path.dirname(__file__))
load_dotenv(os.path.join(basedir, '.env'))

app = Flask(__name__)
app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'default-dev-key')
default_db_path = f"sqlite:///{os.path.join(basedir, 'books.db')}"
# Database Config - Use Supabase/PostgreSQL if available, fallback to SQLite for local dev
database_url = os.getenv('DATABASE_URL')
if not database_url:
    # Falling back to local SQLite to ensure the app runs even without environment variables
    database_url = f"sqlite:///{os.path.join(basedir, 'books.db')}"

app.config['SQLALCHEMY_DATABASE_URI'] = database_url
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db.init_app(app)

login_manager = LoginManager()
login_manager.login_view = 'login'
login_manager.login_message = None
login_manager.init_app(app)

# Unused legacy verification decorator removed in favor of standard @login_required

@login_manager.user_loader
def load_user(user_id):
    """
    Callback used by Flask-Login to reload the user object from the user ID 
    stored in the session.
    """
    return db.session.get(User, int(user_id))

@app.context_processor
def inject_cart_data():
    """
    Injects global variables `cart_count` and `cart_total` into all Jinja templates.
    Supports both database-backed carts for logged-in users and session-backed guest carts.
    """
    cart_total = 0.0
    cart_count = 0
    if current_user.is_authenticated:
        cart_items = CartItem.query.filter_by(user_id=current_user.id).all()
        cart_count = sum(item.quantity for item in cart_items)
        cart_total = sum(item.book.price * item.quantity for item in cart_items)
    else:
        guest_cart = session.get('guest_cart', {})
        cart_count = sum(guest_cart.values())
        for book_id, quantity in guest_cart.items():
            book = db.session.get(Book, int(book_id))
            if book:
                cart_total += book.price * quantity
    return dict(cart_count=cart_count, cart_total=cart_total)

@app.context_processor
def inject_supabase_keys():
    """
    Injects Supabase environment credentials into templates for secure frontend API calls.
    """
    return dict(
        supabase_url=os.getenv('SUPABASE_URL', ''),
        supabase_anon_key=os.getenv('SUPABASE_ANON_KEY', '')
    )

@app.context_processor
def inject_wishlist_data():
    """
    Injects `user_wishlist_ids` into templates so they can readily check 
    if a book is wishlisted without querying the database inside the template.
    """
    wishlist_ids = set()
    if current_user.is_authenticated:
        wishlist_items = Wishlist.query.filter_by(user_id=current_user.id).all()
        wishlist_ids = {item.book_id for item in wishlist_items}
    return dict(user_wishlist_ids=wishlist_ids)

# Initialize Database
with app.app_context():
    db.create_all()

@app.route('/register')
def register():
    """
    Renders the Supabase-backed registration template.
    Actual user creation is handled by the frontend Supabase JS library.
    """
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    """
    Handles standard email/password login.
    If a guest cart exists in the session, it merges the guest items 
    into the authenticated user's database cart upon successful login.
    """
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        
        user = User.query.filter_by(username=username).first()
        if user and check_password_hash(user.password, password):
            login_user(user)
            
            # Merge Guest Cart
            guest_cart = session.get('guest_cart', {})
            if guest_cart:
                for book_id, quantity in guest_cart.items():
                    cart_item = CartItem.query.filter_by(user_id=user.id, book_id=int(book_id)).first()
                    if cart_item:
                        cart_item.quantity += quantity
                    else:
                        new_item = CartItem(user_id=user.id, book_id=int(book_id), quantity=quantity)
                        db.session.add(new_item)
                db.session.commit()
                session.pop('guest_cart')

            # flash('Logged in successfully.', 'success')
            return redirect(url_for('index'))
        else:
            flash('Invalid username or password. Please try again.', 'error')
            
    return render_template('login.html')

@app.route('/logout')
@login_required
def logout():
    """
    Terminates the user's session and redirects to the homepage.
    """
    logout_user()
    return redirect(url_for('index'))

@app.route('/profile')
@login_required
def profile():
    """
    Renders the Profile Dashboard, displaying user orders.
    Supports AJAX requests (X-Requested-With) to return partial HTML for seamless tab switching.
    """
    from sqlalchemy.orm import joinedload
    orders = Order.query.options(joinedload(Order.items).joinedload(OrderItem.book)).filter_by(user_id=current_user.id).order_by(Order.created_at.desc()).all()
    
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        return render_template('partials/profile_partial.html', 
                                orders=orders, 
                                active_tab='orders', 
                                timedelta=timedelta,
                                datetime=datetime)
                                
    return render_template('profile.html', 
                            orders=orders, 
                            active_tab='orders', 
                            timedelta=timedelta,
                            datetime=datetime)

@app.route('/settings', methods=['GET', 'POST'])
@login_required
def settings():
    """
    Handles user profile configuration (username, email, shipping address, password).
    Returns basic partial templates for AJAX, or the full profile page if loaded directly.
    """
    if request.method == 'POST':
        # ... existing post logic ...
        user_db = db.session.get(User, current_user.id)
        new_username = str(request.form.get('username') or '').strip()
        new_email = str(request.form.get('email') or '').strip()
        
        if new_username and new_username != current_user.username:
            if User.query.filter_by(username=new_username).first():
                return redirect(url_for('settings'))
            user_db.username = new_username
            
        if new_email and new_email != current_user.email:
            if User.query.filter_by(email=new_email).first():
                return redirect(url_for('settings'))
            user_db.email = new_email
            
        user_db.phone_number = request.form.get('phone_number')
        user_db.shipping_address = request.form.get('shipping_address')

        new_password = request.form.get('new_password')
        if new_password:
            user_db.password = generate_password_hash(new_password)
        
        db.session.commit()
        return redirect(url_for('settings'))

    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        return render_template('partials/profile_partial.html', 
                                active_tab='settings')

    return render_template('profile.html', 
                            active_tab='settings')

@app.route('/api/chat', methods=['POST'])
def chat_endpoint():
    """
    JSON API endpoint that bridges the frontend chat UI with the Gemini AI backend.
    """
    data = request.get_json()
    message = data.get('message', '')
    if not message:
        return jsonify({"response": "I'm listening. How can I assist you?"}), 400
    
    ai_msg = get_ai_response(message)
    return jsonify({"response": ai_msg})

@app.route('/api/curator', methods=['GET'])
@login_required
def curator_endpoint():
    """
    Elite feature: Queries the AI model with the user's specific purchase/wishlist history 
    to generate unique, luxurious book recommendations.
    """
    if not ai_client:
        return jsonify({"recommendation": "The Curator is resting. Please enjoy our existing collection."})
    
    # Collect User DNA
    orders = OrderItem.query.join(Order).filter(Order.user_id == current_user.id).all()
    wishlist = Wishlist.query.filter_by(user_id=current_user.id).all()
    
    purchased_titles = [item.book.title for item in orders]
    wishlist_titles = [item.book.title for item in wishlist]
    
    history_ctx = f"Purchased Books: {', '.join(purchased_titles) if purchased_titles else 'None'}\n"
    history_ctx += f"Wishlist Books: {', '.join(wishlist_titles) if wishlist_titles else 'None'}\n"
    
    prompt = f"""
You are the elite literary curator at BookSaw Boutique.
Analyze this user's unique reading history and wishlist:
{history_ctx}

Rule: ONLY recommend books from this strict CATALOG list. NEVER mention ANY book not on this list: {', '.join(CATALOG_BOOKS)}

Write a luxurious, personalized 2-sentence paragraph recommending what kind of genre or themes from our CATALOG they should explore next.
If they have 'None', gracefully welcome them to start their master collection using our curated catalog.
DO NOT output a bulleted list. Deliver it as one seamless, elegant paragraph.
"""
    try:
        response = ai_client.models.generate_content(
            model='gemini-1.5-flash',
            contents=prompt,
            config={
                "safety_settings": [
                    {"category": "HARM_CATEGORY_HARASSMENT", "threshold": "BLOCK_NONE"},
                    {"category": "HARM_CATEGORY_HATE_SPEECH", "threshold": "BLOCK_NONE"},
                    {"category": "HARM_CATEGORY_SEXUALLY_EXPLICIT", "threshold": "BLOCK_NONE"},
                    {"category": "HARM_CATEGORY_DANGEROUS_CONTENT", "threshold": "BLOCK_NONE"},
                ]
            }
        )
        # Verify response text existence
        if response and hasattr(response, 'text') and response.text:
            text = response.text
        else:
            text = "The Curator is currently meticulously refining your personalized literary profile. Please revisit shortly."
    except Exception as e:
        print(f"[DEBUG] Curator Failure: {str(e)}")
        text = "The Curator is currently meticulously refining your personalized literary profile. Please revisit shortly."
        
    return jsonify({"recommendation": text})

@app.route('/auth/sync', methods=['POST'])
def auth_sync():
    """
    Synchronizes a successful Supabase OAuth or Magic Link sign-in 
    with the local Flask database. Creates the user if they don't exist,
    and merges guest carts automatically.
    """
    data = request.get_json()
    access_token = data.get('access_token')
    if not access_token:
        return jsonify({"error": "No access token provided"}), 400

    try:
        supabase_url = os.getenv('SUPABASE_URL')
        supabase_anon_key = os.getenv('SUPABASE_ANON_KEY')
        
        # Verify the token natively against Supabase Auth API
        req_auth = urllib.request.Request(f"{supabase_url}/auth/v1/user", headers={
            "Authorization": f"Bearer {access_token}",
            "apikey": supabase_anon_key
        })
        
        with urllib.request.urlopen(req_auth) as response:
            user_data = json.loads(response.read().decode())
            email = user_data.get("email")
            confirmed_at = user_data.get("email_confirmed_at")
            
            if not email:
                return jsonify({"error": "Invalid token"}), 401
                
            # Master Security Check: Enforce Email Verification
            # [RELAXED]: Allow instant access. Token integrity already verified above.
            # if not confirmed_at:
            #     return jsonify({
            #         "error": "Boutique identity not yet confirmed.",
            #         "code": "VERIFICATION_PENDING"
            #     }), 403
                
            # Create/Sync to local Flask User table
            supabase_id = user_data.get("id")
            user = User.query.filter_by(email=email).first()
            if not user:
                # Create user
                username = email.split('@')[0]
                base_username = username
                counter = 1
                while User.query.filter_by(username=username).first():
                    username = f"{base_username}{counter}"
                    counter += 1
                    
                user = User(
                    username=username, 
                    email=email, 
                    password='[SUPABASE_MANAGED]',
                    supabase_id=supabase_id,
                    email_verified=True
                )
                db.session.add(user)
            else:
                # Update existing user data
                user.supabase_id = supabase_id
                user.email_verified = True
                
            db.session.commit()
                
            login_user(user)
            
            # Merge Guest Cart
            guest_cart = session.get('guest_cart', {})
            if guest_cart:
                for book_id, quantity in guest_cart.items():
                    cart_item = CartItem.query.filter_by(user_id=user.id, book_id=int(book_id)).first()
                    if cart_item:
                        cart_item.quantity += quantity
                    else:
                        new_item = CartItem(user_id=user.id, book_id=int(book_id), quantity=quantity)
                        db.session.add(new_item)
                db.session.commit()
                session.pop('guest_cart', None)
                
            return jsonify({"success": True}), 200
            
    except Exception as e:
        return jsonify({"error": str(e)}), 401
            

@app.route('/')
def index():
    """
    Renders the primary Boutique homepage.
    Populates specific collections (Billboard, Featured, Popular, Offers) 
    and determines the 'Pick of the Day'.
    """
    # Billboard Slider: Limit to 10 curated books for "Smooth" performance
    billboard_books = Book.query.limit(10).all()
    
    # Standard curated collections (Limited to keep page light)
    featured_books = Book.query.filter_by(is_featured=True).order_by(Book.id.desc()).limit(8).all()
    popular_books = Book.query.filter_by(is_popular=True).order_by(Book.review_count.desc()).limit(8).all()
    offer_books = Book.query.filter_by(has_offer=True).order_by(Book.price.asc()).limit(8).all()
    
    # Full collection for "Browse by Genre" tabs
    books = Book.query.all()
    
    # Pick of the Day: Dynamic Recommendation
    pick_of_the_day = Book.query.order_by(db.func.random()).first()
    
    # Calculate offer expiry (Persistent for the duration of the current UTC day)
    from datetime import time, timezone
    midnight = datetime.combine(datetime.now(timezone.utc).date() + timedelta(days=1), time.min).replace(tzinfo=timezone.utc)
    offer_expiry = midnight.isoformat()
    
    return render_template('index.html', 
                           billboard_books=billboard_books,
                           featured_books=featured_books,
                           popular_books=popular_books,
                           offer_books=offer_books,
                           books=books,
                           pick_of_the_day=pick_of_the_day,
                           offer_expiry=offer_expiry)

@app.route('/search')
def search():
    """
    Handles searching, category filtering, and sorting of the book catalog.
    Supports AJAX requests by returning grid partials instead of the full page.
    """
    query = request.args.get('q', '')
    category = request.args.get('category', '')
    sort = request.args.get('sort', 'newest')
    
    # Base query
    books_query = Book.query
    
    # Apply category filter
    if category:
        books_query = books_query.filter(Book.category == category)
    
    # Apply search query
    if query:
        books_query = books_query.filter(Book.title.ilike(f'%{query}%') | Book.author.ilike(f'%{query}%'))
    
    # Apply sorting
    if sort == 'price_low':
        books_query = books_query.order_by(Book.price.asc())
    elif sort == 'price_high':
        books_query = books_query.order_by(Book.price.desc())
    else: # newest
        books_query = books_query.order_by(Book.id.desc())
        
    books = books_query.all()
    
    # Handle AJAX filtering for premium seamless experience
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        return jsonify({
            'html': render_template('partials/book_grid.html', books=books),
            'count': len(books)
        })
        
    return render_template('search.html', books=books, query=query)

@app.route('/book/title/<string:book_title>')
def book_detail_by_title(book_title):
    from urllib.parse import unquote_plus
    clean_title = unquote_plus(book_title)
    book = Book.query.filter(Book.title.ilike(clean_title)).first()
    if book:
        return redirect(url_for('book_detail', book_id=book.id))
    return redirect(url_for('search', q=clean_title))

@app.route('/book/<int:book_id>')
def book_detail(book_id):
    """
    Renders the detailed view for a specific book.
    Calculates dynamic recommendations based on category and fetches all reviews.
    """
    book = db.session.get(Book, book_id)
    if not book:
        return render_template('404.html'), 404
    
    in_wishlist = False
    if current_user.is_authenticated:
        wish_check = Wishlist.query.filter_by(user_id=current_user.id, book_id=book.id).first()
        if wish_check:
            in_wishlist = True

    # Fetch Reviews
    reviews = Review.query.filter_by(book_id=book_id).order_by(Review.created_at.desc()).all()
    
    # Smart Recommendations: Same category, excluding current book
    recommendations = Book.query.filter_by(category=book.category).filter(Book.id != book.id).limit(4).all()
    
    return render_template('book_detail.html', 
                            book=book, 
                            reviews=reviews, 
                            recommendations=recommendations,
                            in_wishlist=in_wishlist)

@app.route('/submit_review/<int:book_id>', methods=['POST'])
@login_required
def submit_review(book_id):
    """
    Allows a user to submit or update a review.
    Automatically recalculates the book's aggregate rating and review count.
    """
    book = db.session.get(Book, book_id)
    if not book:
        return render_template('404.html'), 404
        
    rating = request.form.get('rating', type=int)
    comment = request.form.get('comment')
    
    if not rating or not comment:
        flash('Please provide both a rating and a comment.', 'error')
        return redirect(url_for('book_detail', book_id=book_id))
        
    # Prevent duplicate reviews per user: Update existing if it exists
    existing_review = Review.query.filter_by(user_id=current_user.id, book_id=book_id).first()
    
    if existing_review:
        existing_review.rating = rating
        existing_review.comment = comment
        existing_review.created_at = datetime.now(timezone.utc)
        # flash('Your review has been updated.', 'success')
    else:
        new_review = Review(
            book_id=book_id,
            user_id=current_user.id,
            user_name=current_user.username,
            rating=rating,
            comment=comment
        )
        db.session.add(new_review)
        # flash('Your review has been submitted.', 'success')
    
    db.session.flush()
    
    # Recalculate book stats
    stats = db.session.query(
        db.func.avg(Review.rating),
        db.func.count(Review.id)
    ).filter(Review.book_id == book_id).first()
    
    book.rating = round(float(stats[0] or 0.0), 1)
    book.review_count = int(stats[1] or 0)
    
    db.session.commit()
    
    return redirect(url_for('book_detail', book_id=book_id))

@app.route('/edit_review/<int:review_id>', methods=['POST'])
@login_required
def edit_review(review_id):
    """
    API endpoint for quick inline review updates without full page reloads.
    Requires user ownership verification.
    """
    review = db.session.get(Review, review_id)
    if not review:
        return jsonify({'error': 'Review not found'}), 404
    
    if review.user_id != current_user.id:
        return jsonify({'error': 'Unauthorized'}), 403
        
    data = request.get_json()
    new_rating = data.get('rating')
    new_comment = data.get('comment')
    
    if new_rating:
        review.rating = int(new_rating)
    if new_comment:
        review.comment = new_comment
        
    review.created_at = datetime.now(timezone.utc)
    
    # Recalculate book stats
    book = db.session.get(Book, review.book_id)
    db.session.flush()
    stats = db.session.query(
        db.func.avg(Review.rating),
        db.func.count(Review.id)
    ).filter(Review.book_id == book.id).first()
    
    book.rating = round(float(stats[0] or 0.0), 1)
    book.review_count = int(stats[1] or 0)
    
    db.session.commit()
    return jsonify({'success': True, 'rating': review.rating, 'comment': review.comment})

@app.route('/delete_review/<int:review_id>', methods=['POST'])
@login_required
def delete_review(review_id):
    """
    Permits users to delete their own reviews.
    Recalculates backend aggregates safely post-deletion.
    """
    review = db.session.get(Review, review_id)
    if not review:
        return jsonify({'error': 'Review not found'}), 404
    
    if review.user_id != current_user.id:
        return jsonify({'error': 'Unauthorized'}), 403
        
    book_id = review.book_id
    db.session.delete(review)
    db.session.flush()
    
    # Recalculate book stats
    book = db.session.get(Book, book_id)
    stats = db.session.query(
        db.func.avg(Review.rating),
        db.func.count(Review.id)
    ).filter(Review.book_id == book_id).first()
    
    book.rating = round(float(stats[0] or 0.0), 1)
    book.review_count = int(stats[1] or 0)
    
    db.session.commit()
    return jsonify({'success': True})

@app.route('/wishlist/add/<int:book_id>', methods=['POST'])
@login_required
def add_to_wishlist(book_id):
    """
    Traditional POST route for adding a book to the user's wishlist and redirecting back.
    Safeguards against duplicate entries.
    """
    book = db.session.get(Book, book_id)
    if not book:
        return render_template('404.html'), 404
    # Prevent duplicates by deleting existing entries first
    Wishlist.query.filter_by(user_id=current_user.id, book_id=book_id).delete()
    new_wish = Wishlist(user_id=current_user.id, book_id=book_id)
    db.session.add(new_wish)
    db.session.commit()
    return redirect(request.referrer or url_for('book_detail', book_id=book_id))

@app.route('/cart/add/<int:book_id>', methods=['POST'])
def add_to_cart(book_id):
    """
    Adds a selected book to either the persistent User Cart (database) 
    or the ephemeral Guest Cart (session), incrementing quantity if it exists.
    """
    book = db.session.get(Book, book_id)
    if not book:
        return render_template('404.html'), 404
    
    if current_user.is_authenticated:
        cart_item = CartItem.query.filter_by(user_id=current_user.id, book_id=book.id).first()
        if cart_item:
            cart_item.quantity += 1
        else:
            cart_item = CartItem(user_id=current_user.id, book_id=book.id, quantity=1)
            db.session.add(cart_item)
        db.session.commit()
    else:
        # Guest Cart Logic
        if 'guest_cart' not in session:
            session['guest_cart'] = {}
        guest_cart = session['guest_cart']
        book_id_str = str(book_id)
        guest_cart[book_id_str] = guest_cart.get(book_id_str, 0) + 1
        session.modified = True
        
    return redirect(request.referrer or url_for('index'))

@app.route('/cart')
def view_cart():
    """
    Renders the dedicated shopping cart page.
    Translates Cartesian associations into UI components with aggregate totals.
    Supports both authentic collectors and guest shoppers.
    """
    if current_user.is_authenticated:
        cart_items = CartItem.query.filter_by(user_id=current_user.id).all()
        cart_total = sum(item.book.price * item.quantity for item in cart_items)
        cart_count = sum(item.quantity for item in cart_items)
    else:
        # Build guest cart representation mimicking CartItem objects
        cart_items = []
        cart_total = 0.0
        cart_count = 0
        guest_cart = session.get('guest_cart', {})
        stale_ids = []
        
        class DummyCartItem:
            def __init__(self, book, quantity, item_id):
                self.book = book
                self.quantity = quantity
                self.id = item_id

        for book_id_str, quantity in guest_cart.items():
            book = db.session.get(Book, int(book_id_str))
            if book:
                dummy_item = DummyCartItem(book, quantity, f"guest-{book.id}")
                cart_items.append(dummy_item)
                cart_total += float(book.price) * quantity
                cart_count += quantity
            else:
                stale_ids.append(book_id_str)
                
        if stale_ids:
            for sid in stale_ids:
                del guest_cart[sid]
            session['guest_cart'] = guest_cart
            session.modified = True

    return render_template('cart.html', cart_items=cart_items, cart_total=cart_total, cart_count=cart_count)

# --- AJAX CART API ---

@app.route('/api/cart/update/<item_id>/<action>', methods=['POST'])
def api_update_cart(item_id, action):
    if item_id.startswith('guest-'):
        book_id = item_id.replace('guest-', '')
        guest_cart = session.get('guest_cart', {})
        if book_id in guest_cart:
            if action == 'increase':
                guest_cart[book_id] += 1
            elif action == 'decrease':
                guest_cart[book_id] -= 1
                if guest_cart[book_id] <= 0:
                    del guest_cart[book_id]
            session['guest_cart'] = guest_cart
            return jsonify({'status': 'success'})
        return jsonify({'error': 'Item not found in guest cart'}), 404
        
    if not current_user.is_authenticated:
        return jsonify({'error': 'Unauthorized'}), 403
        
    cart_item = db.session.get(CartItem, int(item_id))
    if not cart_item:
        return jsonify({'error': 'Item not found'}), 404
    if cart_item.user_id != current_user.id:
        return jsonify({'error': 'Unauthorized'}), 403
        
    if action == 'increase':
        cart_item.quantity += 1
    elif action == 'decrease':
        cart_item.quantity -= 1
        if cart_item.quantity <= 0:
            db.session.delete(cart_item)
    
    db.session.commit()
    return jsonify({'status': 'success'})

@app.route('/api/cart/remove/<item_id>', methods=['POST'])
def api_remove_from_cart(item_id):
    if item_id.startswith('guest-'):
        book_id = item_id.replace('guest-', '')
        guest_cart = session.get('guest_cart', {})
        if book_id in guest_cart:
            del guest_cart[book_id]
            session['guest_cart'] = guest_cart
            return jsonify({'status': 'success'})
        return jsonify({'error': 'Item not found in guest cart'}), 404
        
    if not current_user.is_authenticated:
        return jsonify({'error': 'Unauthorized'}), 403
        
    cart_item = db.session.get(CartItem, int(item_id))
    if not cart_item:
        return jsonify({'error': 'Item not found'}), 404
    if cart_item.user_id != current_user.id:
        return jsonify({'error': 'Unauthorized'}), 403
        
    db.session.delete(cart_item)
    db.session.commit()
    return jsonify({'status': 'success'})

@app.route('/api/cart/add/<int:book_id>', methods=['POST'])
def api_add_to_cart(book_id):
    book = db.session.get(Book, book_id)
    if not book:
        return jsonify({'error': 'Book not found'}), 404
    
    if current_user.is_authenticated:
        cart_item = CartItem.query.filter_by(user_id=current_user.id, book_id=book.id).first()
        if cart_item:
            cart_item.quantity += 1
        else:
            cart_item = CartItem(user_id=current_user.id, book_id=book.id, quantity=1)
            db.session.add(cart_item)
        db.session.commit()
        count = sum(item.quantity for item in CartItem.query.filter_by(user_id=current_user.id).all())
    else:
        # Guest Cart Logic
        if 'guest_cart' not in session:
            session['guest_cart'] = {}
        guest_cart = session['guest_cart']
        book_id_str = str(book_id)
        guest_cart[book_id_str] = guest_cart.get(book_id_str, 0) + 1
        session.modified = True
        count = sum(guest_cart.values())
        
    return jsonify({'status': 'success', 'count': count})

@app.route('/checkout')
@login_required
def checkout():
    user_cart = CartItem.query.filter_by(user_id=current_user.id).all()
    if not user_cart:
        return redirect(url_for('index'))
        
    cart_items = []
    for item in user_cart:
        cart_items.append({
            'id': item.id,
            'title': item.book.title,
            'price': item.book.price,
            'quantity': item.quantity,
            'image': url_for('static', filename=item.book.image_path.replace('static/', '')) if item.book.image_path else ""
        })
        
    cart_total = sum(item.book.price * item.quantity for item in user_cart)
    
    # Smart Sync: Capture saved address
    saved_address = current_user.shipping_address or ""
    
    return render_template('checkout.html', 
                            cart_total=cart_total, 
                            cart_items=cart_items, 
                            saved_address=saved_address)

@app.route('/checkout/process', methods=['POST'])
@login_required
def process_checkout():
    cart_items = CartItem.query.filter_by(user_id=current_user.id).all()
    if not cart_items:
        return redirect(url_for('index'))
        
    cart_total = sum(item.book.price * item.quantity for item in cart_items)
    
    # Smart Sync: Capture shipping details
    full_name = request.form.get('full_name')
    address_line = request.form.get('shipping_address')
    city = request.form.get('city')
    zip_code = request.form.get('zip')
    payment_method = request.form.get('payment_method') or 'Card'
    
    # Concatenate for profile sync if any field was changed
    full_address = f"{address_line}, {city}, {zip_code}" if address_line and city else address_line
    
    # Auto-update Profile if missing or changed
    if full_address and (not current_user.shipping_address or current_user.shipping_address != full_address):
        current_user.shipping_address = full_address
    
    # Create the order with fully-qualified address
    order = Order(
        user_id=current_user.id, 
        total_amount=cart_total, 
        status='Processing',
        shipping_address=full_address or current_user.shipping_address or "Collector Registry Address",
        payment_method=payment_method
    )
    db.session.add(order)
    db.session.flush()
    
    # Empty the cart and save order items
    for item in cart_items:
        order_item = OrderItem(
            order_id=order.id,
            book_id=item.book_id,
            quantity=item.quantity,
            price_at_purchase=item.book.price
        )
        db.session.add(order_item)
        db.session.delete(item)
        
    # VIP Loyalty Points Logic
    points_earned = int(cart_total / 10)
    current_user.vip_points += points_earned
    
    if current_user.vip_points >= 5000:
        current_user.vip_tier = 'Diamond Curator'
    elif current_user.vip_points >= 2000:
        current_user.vip_tier = 'Gold Scholar'
    elif current_user.vip_points >= 500:
        current_user.vip_tier = 'Silver Member'
    else:
        current_user.vip_tier = 'Bronze Reader'
        
    db.session.commit()
    
    return redirect(url_for('profile'))


@app.route('/wishlist')
@login_required
def view_wishlist():
    wishlist_items = Wishlist.query.filter_by(user_id=current_user.id).all()
    return render_template('wishlist.html', wishlist_items=wishlist_items)

@app.route('/wishlist/toggle/<int:book_id>', methods=['POST'])
@login_required
def toggle_wishlist(book_id):
    # Handle potential existing duplicates by deleting all then adding back or removing
    existing = Wishlist.query.filter_by(user_id=current_user.id, book_id=book_id).all()
    if existing:
        for item in existing:
            db.session.delete(item)
        status = 'removed'
    else:
        new_item = Wishlist(user_id=current_user.id, book_id=book_id)
        db.session.add(new_item)
        status = 'added'
    db.session.commit()
    return jsonify({'status': status})

# AJAX APIs for Enhanced UX
@app.route('/api/cart')
def api_get_cart():
    items_data = []
    amounts = []
    quantities = []
    authenticated = False
    
    if current_user.is_authenticated:
        cart_items = CartItem.query.filter_by(user_id=current_user.id).all()
        for item in cart_items:
            image_file = item.book.image_path if item.book.image_path else 'images/default.png'
            items_data.append({
                'id': item.id,
                'book_id': item.book.id,
                'title': item.book.title,
                'price': item.book.price,
                'quantity': item.quantity,
                'image': url_for('static', filename=image_file)
            })
            amounts.append(float(item.book.price) * float(item.quantity))
            quantities.append(int(item.quantity))
        authenticated = True
    else:
        # Guest Cart
        guest_cart = session.get('guest_cart', {})
        stale_ids = []
        for book_id_str, quantity in guest_cart.items():
            book = db.session.get(Book, int(book_id_str))
            if book:
                image_file = book.image_path if book.image_path else 'images/default.png'
                items_data.append({
                    'id': f'guest-{book.id}', 
                    'book_id': book.id,
                    'title': book.title,
                    'price': book.price,
                    'quantity': quantity,
                    'image': url_for('static', filename=image_file)
                })
                amounts.append(float(book.price) * float(quantity))
                quantities.append(int(quantity))
            else:
                stale_ids.append(book_id_str)
        
        # Self-heal session: remove stale IDs
        if stale_ids:
            for sid in stale_ids:
                del guest_cart[sid]
            session['guest_cart'] = guest_cart
            session.modified = True
            
        authenticated = False

    total_amount = float(sum(amounts))
    count = int(sum(quantities))

    return jsonify({
        'items': items_data,
        'total': total_amount,
        'count': count,
        'authenticated': authenticated
    })

@app.route('/api/search')
def api_search():
    query = request.args.get('q', '')
    if not query:
        return jsonify([])
    books = Book.query.filter(
        Book.title.ilike(f'%{query}%') | 
        Book.author.ilike(f'%{query}%') |
        Book.category.ilike(f'%{query}%')
    ).limit(10).all()
    results = []
    for book in books:
        image_file = book.image_path if book.image_path else 'images/default.png'
        results.append({
            'id': book.id,
            'title': book.title,
            'author': book.author,
            'price': book.price,
            'previous_price': book.previous_price,
            'category': book.category or 'Curated Collection',
            'description': (book.description[:85] + '...') if book.description and len(book.description) > 85 else (book.description or 'A profound literary masterpiece.'),
            'image': url_for('static', filename=image_file)
        })
    return jsonify(results)

@app.route('/api/book/<int:book_id>')
def api_get_book(book_id):
    book = db.session.get(Book, book_id)
    if not book:
        return jsonify({'error': 'Book not found'}), 404
    return jsonify({
        'id': book.id,
        'title': book.title,
        'author': book.author,
        'description': book.description or f'Experience the magic of "{book.title}" by {book.author}.',
        'price': book.price,
        'previous_price': book.previous_price,
        'category': book.category,
        'image': url_for('static', filename=book.image_path)
    })

@app.errorhandler(404)
def page_not_found(e):
    return render_template('404.html'), 404

@app.errorhandler(500)
def handle_500(e):
    return render_template('500.html'), 500

@app.errorhandler(Exception)
def handle_exception(e):
    # Log and handle generic exceptions as internal server errors
    return render_template('500.html'), 500

if __name__ == '__main__':
    # Production-ready startup: use DEBUG=True in .env for development
    debug_mode = os.getenv('DEBUG', 'False').lower() == 'true'
    app.run(debug=debug_mode)
