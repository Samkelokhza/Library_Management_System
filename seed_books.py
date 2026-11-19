"""Script to populate the database with 100+ books across categories."""
import random
from db import get_db, init_db

def seed():
    init_db()
    conn = get_db()
    
    count = conn.execute("SELECT COUNT(*) FROM books").fetchone()[0]
    if count > 0:
        print(f"Database already has {count} books. Skipping seed.")
        return

    categories = {
        "Computer Science": [
            ("Clean Code", "Robert C. Martin"), ("The Pragmatic Programmer", "Andrew Hunt"),
            ("Introduction to Algorithms", "Thomas H. Cormen"), ("Design Patterns", "Erich Gamma"),
            ("You Don't Know JS", "Kyle Simpson"), ("Python Crash Course", "Eric Matthes"),
            ("Automate the Boring Stuff", "Al Sweigart"), ("Eloquent JavaScript", "Marijn Haverbeke"),
            ("The Mythical Man-Month", "Frederick P. Brooks"), ("Code Complete", "Steve McConnell")
        ],
        "Fiction": [
            ("The Great Gatsby", "F. Scott Fitzgerald"), ("1984", "George Orwell"),
            ("To Kill a Mockingbird", "Harper Lee"), ("The Hobbit", "J.R.R. Tolkien"),
            ("The Catcher in the Rye", "J.D. Salinger"), ("Dune", "Frank Herbert"),
            ("Neuromancer", "William Gibson"), ("Fahrenheit 451", "Ray Bradbury"),
            ("Brave New World", "Aldous Huxley"), ("The Road", "Cormac McCarthy")
        ],
        "Science": [
            ("A Brief History of Time", "Stephen Hawking"), ("Cosmos", "Carl Sagan"),
            ("The Selfish Gene", "Richard Dawkins"), ("Silent Spring", "Rachel Carson"),
            ("The Code Breaker", "Walter Isaacson"), ("Thinking, Fast and Slow", "Daniel Kahneman"),
            ("Sapiens", "Yuval Noah Harari"), ("The Origin of Species", "Charles Darwin"),
            ("Astrophysics for People in a Hurry", "Neil deGrasse Tyson"), ("Entangled Life", "Merlin Sheldrake")
        ],
        "History": [
            ("Guns, Germs, and Steel", "Jared Diamond"), ("1776", "David McCullough"),
            ("The Silk Roads", "Peter Frankopan"), ("SPQR", "Mary Beard"),
            ("The Wright Brothers", "David McCullough"), ("Alexander Hamilton", "Ron Chernow"),
            ("The Guns of August", "Barbara W. Tuchman"), ("Bury My Heart at Wounded Knee", "Dee Brown"),
            ("The Histories", "Herodotus"), ("The Rise and Fall of the Third Reich", "William L. Shirer")
        ],
        "Business & Economics": [
            ("Zero to One", "Peter Thiel"), ("The Lean Startup", "Eric Ries"),
            ("Thinking in Systems", "Donella Meadows"), ("Capital in the Twenty-First Century", "Thomas Piketty"),
            ("Freakonomics", "Steven D. Levitt"), ("The Psychology of Money", "Morgan Housel"),
            ("Good to Great", "James C. Collins"), ("The Innovator's Dilemma", "Clayton M. Christensen"),
            ("Rich Dad Poor Dad", "Robert T. Kiyosaki"), ("Atomic Habits", "James Clear")
        ]
    }

    inserted = 0
    for category, books in categories.items():
        for title, author in books:
            copies = random.choice([2, 3])
            code = f"BK-{category[:2].upper()}-{inserted+1:03d}"
            
            # Save title and category separately
            conn.execute(
                "INSERT INTO books (code, title, author, category, available) VALUES (?, ?, ?, ?, ?)",
                (code, title, author, category, copies)
            )
            inserted += 1
            
    conn.commit()
    conn.close()
    print(f"Successfully added {inserted} books across categories!")

if __name__ == "__main__":
    seed()