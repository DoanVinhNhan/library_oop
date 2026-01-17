import random
import uuid
import math
import requests
from datetime import datetime, timedelta
from app import create_app, db
from app.services.user_factory import UserFactory
from app.services.auth_service import AuthService
from app.models.catalog import Biblio, BookItem
from app.models.circulation import Loan, LoanStatus
from app.models.daos.user_dao import AccountDAO, MemberDAO

# --- Helper Generators ---
FIRST_NAMES = ["James", "Mary", "John", "Patricia", "Robert", "Jennifer", "Michael", "Linda", "William", "Elizabeth", "David", "Barbara", "Richard", "Susan", "Joseph", "Jessica", "Thomas", "Sarah", "Charles", "Karen"]
LAST_NAMES = ["Smith", "Johnson", "Williams", "Brown", "Jones", "Garcia", "Miller", "Davis", "Rodriguez", "Martinez", "Hernandez", "Lopez", "Gonzalez", "Wilson", "Anderson", "Thomas", "Taylor", "Moore", "Jackson", "Martin"]

def gen_name():
    return f"{random.choice(FIRST_NAMES)} {random.choice(LAST_NAMES)}"

def exponential_random(lam=1.0):
    return -math.log(1.0 - random.random()) / lam

def fetch_real_books(count=500):
    """Fetch real books from Google Books API"""
    books = []
    # Diverse categories to get a good mix
    queries = [
        "python programming", "java", "web development", "javascript", "cloud computing",
        "artificial intelligence", "data science", "cybersecurity", "algorithms",
        "classic fiction", "science fiction", "fantasy novel", "mystery thriller",
        "modern history", "ancient civilization", "philosophy", "psychology",
        "business strategy", "marketing", "economics", "finance",
        "cooking", "gastronomy", "art history", "photography", "travel guide",
        "biography", "memoir", "self help", "health fitness"
    ]
    
    print(f"Fetching up to {count} real books from Google Books API (this may take a minute)...")
    
    seen_isbns = set()
    
    for q in queries:
        if len(books) >= count:
            break
            
        print(f"  Querying: {q}...")
        # Fetch 2 pages per query to get more depth
        for start_index in [0, 40]: 
            if len(books) >= count:
                break
                
            try:
                url = f"https://www.googleapis.com/books/v1/volumes?q={q}&maxResults=40&startIndex={start_index}&langRestrict=en"
                res = requests.get(url, timeout=10)
                if res.status_code == 200:
                    data = res.json()
                    if 'items' not in data:
                        break
                        
                    for item in data['items']:
                        vol = item.get('volumeInfo', {})
                        
                        # Get ISBN
                        identifiers = vol.get('industryIdentifiers', [])
                        isbn = None
                        for ident in identifiers:
                            if ident['type'] == 'ISBN_13':
                                isbn = ident['identifier']
                                break
                        
                        # If no ISBN-13, try 10 or skip. Let's strictly require ISBN-13 for quality, 
                        # or fallback to generated ID if we really want the book.
                        # User wants REAL data, so let's skip if no standard ID.
                        if not isbn or isbn in seen_isbns:
                            continue
                            
                        seen_isbns.add(isbn)
                        
                        # Get Cover
                        image_links = vol.get('imageLinks', {})
                        cover_url = image_links.get('thumbnail') or image_links.get('smallThumbnail')
                        
                        # STRICT: User requires real covers. Skip if no cover.
                        if not cover_url:
                            continue
                            
                        # Upgrade resolution if possible (Google Books specific trick)
                        cover_url = cover_url.replace('http:', 'https:')
                        cover_url = cover_url.replace('&zoom=1', '&zoom=0') # Try to get unscaled/larger
                        
                        # Map Categories
                        category = "Non-Fiction"
                        api_cats = vol.get('categories', [])
                        if api_cats:
                            main_cat = api_cats[0].lower()
                            if 'fiction' in main_cat or 'fantasy' in main_cat or 'novel' in main_cat:
                                category = 'Fiction'
                            elif 'computer' in main_cat or 'technology' in main_cat or 'science' in main_cat:
                                category = 'Technology'
                            elif 'history' in main_cat:
                                category = 'History'
                            elif 'business' in main_cat or 'economics' in main_cat:
                                category = 'Non-Fiction' # or Business
                            elif 'biography' in main_cat:
                                category = 'Biography'
                            elif 'science' in main_cat:
                                category = 'Science'
                                
                        
                        book = {
                            'title': vol.get('title'),
                            'author': ", ".join(vol.get('authors', ['Unknown'])),
                            'isbn': isbn,
                            'publisher': vol.get('publisher', 'Unknown Publisher'),
                            'publication_year': int(vol.get('publishedDate', '2000')[:4]) if vol.get('publishedDate') else 2020,
                            'description': vol.get('description', 'No description available.'),
                            'language': vol.get('language', 'en'),
                            'pages': vol.get('pageCount', random.randint(200, 500)),
                            'category': category,
                            'edition': None,
                            'cover_image_url': cover_url
                        }
                        books.append(book)
                        if len(books) >= count:
                            break
            except Exception as e:
                print(f"    Error fetching for query {q}: {e}")
            
    print(f"  ✓ Fetched {len(books)} unique real books.")
    return books

def seed_database():
    app = create_app('development')
    with app.app_context():
        print(">>> STARTING DATABASE SEEDING <<<")
        db.create_all()
        
        dao = AccountDAO()
        member_dao = MemberDAO()
        
        # Pre-calculate hash for performance
        default_pw_hash = AuthService.hash_password('123456')

        # 1. Seed Staff
        print("--- 1. Seeding Staff Accounts ---")
        staff_data = [
            ('ADMIN', 'admin', 'admin@lms.com', 'System Administrator', None),
            ('LIBRARIAN', 'lib', 'lib@lms.com', 'Sarah Librarian', 'EMP001'),
        ]
        
        for role, username, email, fullname, empid in staff_data:
            user = dao.find_by_username(username)
            if not user:
                u = UserFactory.create_user(role, username=username, email=email, password_hash=default_pw_hash, full_name=fullname, employee_id=empid)
                db.session.add(u)
        db.session.commit()

        # 2. Seed Members (300 Users)
        print(f"--- 2. Seeding Members ---")
        existing_members = member_dao.find_all_members()
        count_members = len(existing_members)
        needed_members = 300 - count_members
        
        if needed_members > 0:
            print(f"  Generating {needed_members} new members...")
            for i in range(needed_members):
                idx = count_members + i + 1
                fullname = gen_name()
                username = f"member{idx}"
                email = f"member{idx}@example.com"
                
                m = UserFactory.create_user('MEMBER', username=username, email=email, password_hash=default_pw_hash, full_name=fullname, card_number=f"CARD-{uuid.uuid4().hex[:8].upper()}")
                db.session.add(m)
            db.session.commit()
            
        all_members = member_dao.find_all_members()

        # 3. Seed Books (Mixed: Api + Generated)
        print(f"--- 3. Seeding Books ---")
        
        # 3a. PURGE FAKE DATA (User Request: "Why do I see fake covers?")
        # We need to remove books that have the old Faker/Unsplash covers
        print("  Cleaning up old fake data...")
        fake_identifiers = ['unsplash', 'placehold.co', 'via.placeholder']
        
        # Get all biblios to check - doing this in python to avoid complex queries, 
        # but for performance in prod we'd use SQL. Here dataset is small (<2000).
        existing_biblios = Biblio.query.all()
        deleted_count = 0
        
        for b in existing_biblios:
            is_fake = False
            # Check title for "Generic" patterns if desired, but cover is the main indicator
            if not b.cover_image_url:
                is_fake = True
            elif any(x in b.cover_image_url for x in fake_identifiers):
                is_fake = True
                
            if is_fake:
                # We need to be careful about dependent records (Items/Loans). 
                # If we delete the book, we might break loans.
                # Ideally, we just UPDATE the book with real data if we could match it, 
                # but since it's "Fake", we better delete it if NO loans exist, 
                # OR we just let the new seed add MORE real books and user ignores the old ones?
                # The user asked "Why do I see fake covers", so they want them GONE.
                
                # Let's delete the items first
                for item in b.items:
                    # Check loans for this item
                    loans = Loan.query.filter_by(item_barcode=item.barcode).all()
                    for l in loans:
                        db.session.delete(l)
                    db.session.delete(item)
                
                db.session.delete(b)
                deleted_count += 1
                
        if deleted_count > 0:
            db.session.commit()
            print(f"  ✓ Purged {deleted_count} books with fake/missing covers.")

        existing_books_count = Biblio.query.count()
        needed_books = 500 - existing_books_count # Target 500 real books
        
        all_items = []
        if needed_books > 0:
            # Try to fetch real books first
            real_books = fetch_real_books(max(needed_books, 100)) 
            
            # Add Real Books
            for rb in real_books:
                if not Biblio.query.filter_by(isbn=rb['isbn']).first():
                    biblio = Biblio(**rb)
                    db.session.add(biblio)
            db.session.commit()
            
            # Note: We won't generate fake books anymore as per user request.
            # If API fails to get enough, we just stick with what we have.
                
        # 4. Seed Book Items (Physical Copies)
        print("--- 4. Seeding Physical Book Copies ---")
        all_books = Biblio.query.all()
        for book in all_books:
            if not book.items:
                copies = random.randint(1, 4)
                for c in range(copies):
                    barcode = f"B{book.id:04d}-C{c+1}"
                    item = BookItem(barcode=barcode, biblio_id=book.id, location="Main Library")
                    db.session.add(item)
                    all_items.append(item)
        db.session.commit()

        # Reload items
        all_items = BookItem.query.all()

        # 5. Seed Loans
        print("--- 5. Seeding Loans ---")
        existing_loans = Loan.query.count()
        needed_loans = 5000 - existing_loans
        
        if needed_loans > 0 and all_members and all_items:
            print(f"  Generating {needed_loans} loans...")
            for i in range(needed_loans):
                member = random.choice(all_members)
                item = random.choice(all_items)
                
                days_ago = int(exponential_random(0.05))
                loan_date = datetime.utcnow() - timedelta(days=days_ago)
                due_date = loan_date + timedelta(days=14)
                
                if random.random() < 0.7:
                    return_date = loan_date + timedelta(days=random.randint(1, 20))
                    status = LoanStatus.RETURNED
                else:
                    return_date = None
                    status = LoanStatus.ACTIVE
                
                loan = Loan(
                    member_id=member.id,
                    item_barcode=item.barcode,
                    loan_date=loan_date,
                    due_date=due_date,
                    return_date=return_date,
                    status=status
                )
                db.session.add(loan)
                if i % 500 == 0:
                    db.session.commit()
            db.session.commit()

        print("\n>>> SEEDING COMPLETE <<<")
        print(f"Total Books: {Biblio.query.count()}")
        print(f"Total Items: {BookItem.query.count()}")
        print(f"Total Members: {len(all_members)}")

if __name__ == '__main__':
    seed_database()
