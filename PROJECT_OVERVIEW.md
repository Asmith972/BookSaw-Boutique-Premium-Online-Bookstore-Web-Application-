# Project Overview: BookSaw Boutique

BookSaw Boutique is a premium, curated digital bookstore application designed with an "Elite Luxury" aesthetic. It features a robust Flask-based backend, a production-grade MySQL database, and a highly responsive, theater-like frontend experience.

## 1. Technical Architecture

### Backend (Python/Flask)
- **Framework**: Flask 3.0.0
- **ORM**: SQLAlchemy for seamless database interaction.
- **Authentication**: Secure user sessions powered by `Flask-Login` and `Werkzeug` high-entropy password hashing.
- **Logic**: Centralized in `app.py`, managing routes for the 21-book curated catalog, real-time cart calculations, and secure user profiles.

### 2. Database Schema (MySQL)
The application utilizes a relational schema in `booksaw_db`, optimized for e-commerce performance and data integrity.

#### Tables & Entities:
- **`user`**: The foundation of the platform. Stores unique identifiers, encrypted passwords (using `scrypt`), email addresses, and optional profile metadata like phone numbers and shipping addresses.
- **`book`**: The central catalog. Each record defines a book's identity (Title, Author, Genre), pricing, inventory details, and paths to premium Amazon-style photography.
- **`cart_item`**: Manages the transient state of a user's shopping bag. Connects a `user` to multiple `books` with specific quantities before checkout.
- **`orders`**: (Formerly `order`) Stores finalized transaction headers. Contains the total amount, payment status, chosen payment method (e.g., UPI), and the snapshot of the shipping address at the time of purchase.
- **`order_item`**: A granular breakdown of each order. Records the specific books purchased, their quantities, and the *price at the moment of purchase* to ensure historical accuracy.
- **`review`**: Captures the "Boutique" community's voice. Stores 1-5 star ratings and textual feedback, linked to both a specific book and the user who wrote it.
- **`wishlist`**: Allows users to curate their own collections. A simple junction table tracking books that users intend to purchase in the future.

#### Optimization & Scaling:
- **Reserved Word Resolution**: The system successfully migrated from the reserved `order` keyword to `orders` to ensure full MySQL compatibility.
- **Relational Integrity**: Foreign keys ensure that deleting a user or book correctly manages orphans in dependent tables (like reviews or cart items).
- **Encoding**: Fully standardized on `utf8mb4` to support premium typography and international characters in book titles.


### Frontend (Modern Web Stack)
- **Structure**: Semantic HTML5.
- **Styling**: A hybrid of Vanilla CSS and TailwindCSS for high-precision layout control.
- **Key Component: The Elite Slider**: A custom carousel featuring `mix-blend-multiply` book cover rendering, 2:3 aspect ratio standardization, and a theater-style centered content container.

## 2. Development Journey & Evolution

### Phase 1: Stabilization & Growth
Initially, the project utilized a local SQLite database and faced schema constraints. We successfully:
- Stabilized the 21-book curated collection.
- Debugged wishlist and cart persistence.
- Hardened authentication logic by increasing password storage to 255 characters to accommodate modern hashes.

### Phase 2: Production Hardening
The application was migrated to a dedicated MySQL server to support concurrent users and ensure data durability.
- **Sanitization**: Implemented `safe_str` utilities to handle legacy data artifacts.
- **Optimization**: Pruned over 100KB of legacy databases and redundant code to create the leanest possible production build.

### Phase 3: Aesthetic Mastery
The UI was overhauled to transition from a standard template to a "Boutique" experience:
- **Centered Layout**: Implemented a `1200px` max-width horizon for all hero content.
- **Micro-Animations**: Refined typography and spacing for a sleek, high-end feel.
- **Responsiveness**: Ensured the complex slider collapses gracefully for mobile readers.

## 3. Maintenance & Scalability
- **Virtual Environment**: Powered by `.venv` for isolated dependency management.
- **Seeding**: The `rebuild_perfect_library.py` script remains available for fresh catalog deployments.
- **Production Ready**: The app is optimized for immediate deployment with `pymysql` and `cryptography` drivers.

---
**BookSaw Boutique** - *Curated Literature for the Discerning Reader.*
