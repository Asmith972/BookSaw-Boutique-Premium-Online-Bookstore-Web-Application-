import os
import random
from app import app, db, Book, Review, User
from werkzeug.security import generate_password_hash

# 150+ Unique Luxury Patron Names
PATRON_NAMES = [
    "Sebastian Vane", "Ophelia Thorne", "Julian Blackwood", "Isabella Montgomery", "Arthur Pendelton", 
    "Victoria Sterling", "Marcus Thorne", "Eleanor Vance", "Nathaniel Cross", "Sophia Sterling",
    "Benedict Cumberpatch", "Cordelia Gray", "Theodore Whitlock", "Genevieve LaCroix", "Alistair Finch",
    "Penelope Weaver", "Gideon Graves", "Seraphina Moon", "Jasper Night", "Evangeline Starr",
    "Maximilian Gold", "Florence Nightingale", "Oliver Twist", "Beatrix Potter", "Clara Oswald",
    "Desmond Miles", "Evelyn Salt", "Felix Argyle", "Georgia Miller", "Hugo Strange",
    "Iris West", "Jack Reacher", "Katherine Pierce", "Leo Fitz", "Mia Wallace",
    "Noah Calhoun", "Olivia Pope", "Peter Parker", "Quinn Fabray", "Riley Reid",
    "Samuel Drake", "Tessa Gray", "Ulysses Grant", "Violet Baudelaire", "Walter White",
    "Xander Harris", "Yvonne Strahovski", "Zane Truesdale", "Abigail Williams", "Barney Stinson",
    "Catelyn Stark", "Daryl Dixon", "Ellie Williams", "Finnick Odair", "Gale Hawthorne",
    "Holly Golightly", "Irene Adler", "James Bond", "Katniss Everdeen", "Lara Croft",
    "Michael Corleone", "Nancy Drew", "Oscar Wilde", "Paul Atreides", "Queenie Goldstein",
    "Rick Grimes", "Sherlock Holmes", "Tony Stark", "Ursula Buffay", "Vito Corleone",
    "Winston Smith", "Xena Warrior", "Yoda Master", "Zelda Princess", "Atticus Finch",
    "Bilbo Baggins", "Caspian X", "Dorian Gray", "Elizabeth Bennet", "Frodo Baggins",
    "Gandalf Grey", "Hester Prynne", "Ishmael Whale", "Jane Eyre", "Kim K.",
    "Lisbeth Salander", "Mowgli Jungle", "Nellie Bly", "Othello Moor", "Pip Pirrip",
    "Quasimodo Hunch", "Romeo Montague", "Scout Finch", "Tom Sawyer", "Uncle Tom",
    "Valjean Jean", "Willy Wonka", "Xavier Prof", "Yossarian Catch", "Zivago Dr.",
    "Aria Montgomery", "Bree Van De Kamp", "Chuck Bass", "Dan Humphrey", "Elena Gilbert",
    "Frank Underwood", "Gemma Teller", "Harvey Specter", "Ida Blankenship", "Jax Teller",
    "Kurt Hummel", "Lorelai Gilmore", "Meredith Grey", "Nate Archibald", "Otis Milburn",
    "Piper Chapman", "Quinn James", "Raylan Givens", "Sookie Stackhouse", "Tyrion Lannister",
    "Uhtred Ragnarson", "Veronica Mars", "Walter Bishop", "Xena Warrior", "Ygritte Wild",
    "Zoe Washburne", "Adelaide Kane", "Byron Lord", "Cora Crawley", "Downton Abbey",
    "Edith Crawley", "Fitzwilliam Darcy", "Georgiana Darcy", "Heathcliff Emily", "Ianthe Ford",
    "Jasper Cullen", "Keira Knightley", "Lydia Bennet", "Mary Crawford", "Newman Paul",
    "Oberyn Martell", "Portia Woodman", "Quincy Jones", "Rosalind Russell", "Scarlett O'Hara"
]

# 50+ Unique Boutique Comments
LUXURY_COMMENTS = [
    "A profound literary masterpiece that explores the depths of the human experience.",
    "Breathtaking prose and an unforgettable journey. Highly recommended.",
    "A stunning achievement. The pacing and character development are completely immersive.",
    "An absolute requirement for your personal library. Exquisitely crafted.",
    "Beautifully presented and even better to read. A truly premium addition.",
    "I was entirely captivated from the first page until the magnificent conclusion.",
    "The intellectual depth of this piece is unparalleled. A triumph.",
    "Remarkable structural elegance. This belongs on every collector's shelf.",
    "A rare gem that lingers in the mind long after the final chapter.",
    "Sophisticated, challenging, and ultimately rewarding. A masterpiece.",
    "The narrative complexity is handled with such grace. Truly impressive.",
    "An evocative and powerful exploration of timeless themes.",
    "Exemplary storytelling. This work sets a new standard for the genre.",
    "The author's voice is both unique and hauntingly familiar.",
    "A brilliant fusion of style and substance. Perfectly curated.",
    "Every word feels balanced and necessary. A joy to experience.",
    "The emotional resonance of this book is profound.",
    "A meticulous and daring work of literature.",
    "This edition is a testament to the enduring power of the written word.",
    "A visionary work that challenges the boundaries of traditional narrative.",
    "The depth of research and insight is truly commendable.",
    "A beautifully haunting journey into the unknown.",
    "Rich, layered, and infinitely re-readable.",
    "A cornerstone of modern thought, presented with absolute elegance.",
    "The craftsmanship in this volume is simply breath-taking.",
    "A compelling narrative that demands and rewards full attention.",
    "Exquisitely timed and flawlessly executed.",
    "A landmark in its field. Required reading for the discerning collector.",
    "Themes of hope and despair are woven together with expert precision.",
    "A sublime reading experience from start to finish.",
    "The characters are rendered with such lifelike detail, they feel real.",
    "An insightful and deeply moving account of the human condition.",
    "A stylistic masterpiece that bridges the gap between art and literature.",
    "Powerful, evocative, and deeply satisfying.",
    "A masterful exploration of the intersection between myth and reality.",
    "The prose is like fine silk—smooth, strong, and beautiful.",
    "A transformative work that changes how one views the world.",
    "Brilliantly paced and exceptionally well-written.",
    "A towering achievement in contemporary literature.",
    "The intellectual rigor of this work is truly refreshing.",
    "A lyrical and haunting exploration of memory and loss.",
    "Perfectly captures the zeitgeist of our age.",
    "A daring and important work that speaks truth to power.",
    "The attention to detail in this boutique edition is unprecedented.",
    "A rich tapestry of ideas and emotions.",
    "Simply the most important book I've read this decade.",
    "A flawless execution of a brilliant concept.",
    "The harmony between text and theme is perfect.",
    "A profound and lasting contribution to the literary canon.",
    "An unforgettable journey through the landscape of the soul."
]

def main():
    with app.app_context():
        print("--- Initiating Boutique Review Refresh ---")
        
        # 1. Wipe existing reviews to ensure clean slate
        print("Wiping existing reviews...")
        Review.query.delete()
        
        # 2. Re-establish system curator user
        curator = User.query.filter_by(username='system_curator').first()
        if not curator:
            curator = User(
                username='system_curator',
                email='curator@booksaw.com',
                password=generate_password_hash('masterkey123')
            )
            db.session.add(curator)
            db.session.commit()

        # 3. Generate Unique Reviews
        all_books = Book.query.all()
        for i, book in enumerate(all_books):
            num_reviews = random.randint(3, 7) # More reviews for better feel
            
            # Select random unique names for THIS book
            names = random.sample(PATRON_NAMES, num_reviews)
            # Select random unique comments for THIS book
            comments = random.sample(LUXURY_COMMENTS, num_reviews)
            
            for j in range(num_reviews):
                rating = random.choices([4, 5], weights=[30, 70])[0]
                new_review = Review(
                    book_id=book.id,
                    user_id=curator.id,
                    rating=rating,
                    comment=comments[j],
                    user_name=names[j]
                )
                db.session.add(new_review)
            
            # Sync book rating based on new reviews
            avg_rating = sum([4 if random.random() < 0.3 else 5 for _ in range(num_reviews)]) / num_reviews
            book.rating = round(avg_rating, 1)
            book.review_count = num_reviews * random.randint(5, 50) # Scale it to look "Popular"
            
            if (i+1) % 10 == 0:
                print(f"Processed reviews for {i+1} books...")
                db.session.commit()
                
        db.session.commit()
        print("--- Final Boutique Review Revamp Complete ---")

if __name__ == "__main__":
    main()
