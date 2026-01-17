from app import create_app, db
from app.models.catalog import Biblio
from app.models.circulation import Loan

app = create_app('development')

with app.app_context():
    print("--- DATA VERIFICATION REPORT ---")
    
    # Check Biblios
    total_books = Biblio.query.count()
    real_covers = Biblio.query.filter(Biblio.cover_image_url.like('http%')).count()
    fake_covers = Biblio.query.filter(Biblio.cover_image_url.like('%placeholder%')).count()
    
    print(f"Total Books: {total_books}")
    print(f"Real API Covers (approx): {real_covers}")
    print(f"Placeholder Covers: {fake_covers}")
    
    if fake_covers > 0:
        print("WARNING: FOUND FAKE COVERS! The purge step may have missed some.")
        fakes = Biblio.query.filter(Biblio.cover_image_url.like('%placeholder%')).limit(3).all()
        for f in fakes:
            print(f"  - Fake: {f.title} ({f.cover_image_url})")

    # Check for 'Python' books ensuring Catalog Screenshot will work
    python_books = Biblio.query.filter(Biblio.title.ilike('%python%')).count()
    print(f"Books with 'Python' in title: {python_books}")
    
    if python_books == 0:
        print("CRITICAL: No 'Python' books found. The screenshot script searching for 'Python' will show empty results!")
        # Suggest a better search term
        common = db.session.query(Biblio.title).limit(5).all()
        print("Sample existing titles:", [c[0] for c in common])

    # Check Loans (for Dashboard)
    total_loans = Loan.query.count()
    print(f"Total Loans: {total_loans}")
    if total_loans == 0:
        print("CRITICAL: No loans found. Admin Dashboard will show all zeros!")
        
    print("--------------------------------")
