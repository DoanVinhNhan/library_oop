from flask import Blueprint, request, jsonify
from app.services.catalog_service import CatalogService
from app.controllers.decorators import role_required

catalog_bp = Blueprint('catalog', __name__, url_prefix='/catalog')
catalog_service = CatalogService()

@catalog_bp.route('/biblio', methods=['POST'])
@role_required('LIBRARIAN', 'ADMIN')
def add_biblio():
    # In real app: check for Librarian permission here
    data = request.json
    biblio = catalog_service.add_biblio(data)
    return jsonify({'message': 'Biblio created', 'id': biblio.id}), 201

@catalog_bp.route('/item', methods=['POST'])
@role_required('LIBRARIAN', 'ADMIN')
def add_item():
    data = request.json
    item, error = catalog_service.add_book_item(data['biblio_id'], data['barcode'], data.get('location'))
    if error:
        return jsonify({'error': error}), 400
    return jsonify({'message': 'Item created', 'id': item.id}), 201

@catalog_bp.route('/<int:biblio_id>/items', methods=['POST'])
@role_required('LIBRARIAN', 'ADMIN')
def add_item_to_biblio(biblio_id):
    data = request.json
    item, error = catalog_service.add_book_item(biblio_id, data['barcode'], data.get('location'))
    if error:
        return jsonify({'error': error}), 400
    return jsonify({'message': 'Item created', 'id': item.id}), 201

@catalog_bp.route('/<int:biblio_id>', methods=['GET'])
def get_book(biblio_id):
    """Get single book details as JSON"""
    from app.models.catalog import Biblio
    biblio = Biblio.query.get(biblio_id)
    if not biblio:
        return jsonify({'error': 'Book not found'}), 404
    
    return jsonify({
        'id': biblio.id,
        'title': biblio.title,
        'author': biblio.author,
        'isbn': biblio.isbn,
        'publisher': biblio.publisher,
        'publication_year': biblio.publication_year,
        'description': biblio.description,
        'language': biblio.language,
        'pages': biblio.pages,
        'category': biblio.category,
        'cover_image_url': biblio.cover_image_url,
        'edition': biblio.edition
    }), 200

@catalog_bp.route('/<int:biblio_id>', methods=['PUT'])
@role_required('LIBRARIAN', 'ADMIN')
def update_book(biblio_id):
    data = request.json
    biblio, error = catalog_service.update_biblio(biblio_id, data)
    if error:
        return jsonify({'error': error}), 404
    return jsonify({'message': 'Book updated successfully'}), 200

@catalog_bp.route('/<int:biblio_id>', methods=['DELETE'])
@role_required('LIBRARIAN', 'ADMIN')
def delete_book(biblio_id):
    error = catalog_service.delete_biblio(biblio_id)
    if error:
        return jsonify({'error': error}), 400
    return jsonify({'message': 'Book deleted successfully'}), 200

@catalog_bp.route('/import', methods=['POST'])
@role_required('LIBRARIAN', 'ADMIN')
def import_books():
    if 'file' not in request.files:
        return jsonify({'error': 'No file uploaded'}), 400
    file = request.files['file']
    if file.filename == '':
        return jsonify({'error': 'No file selected'}), 400
        
    try:
        content = file.read()
        count, errors = catalog_service.bulk_import(content, file.filename)
        return jsonify({
            'message': f'Imported {count} books successfully. {len(errors)} errors.',
            'errors': errors
        }), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@catalog_bp.route('/search', methods=['GET'])
def search():
    query = request.args.get('q')
    strategy = request.args.get('by', 'TITLE').upper()
    
    # Check for advanced filters
    advanced_filters = {}
    if request.args.get('title'): advanced_filters['title'] = request.args.get('title')
    if request.args.get('author'): advanced_filters['author'] = request.args.get('author')
    if request.args.get('isbn'): advanced_filters['isbn'] = request.args.get('isbn')
    if request.args.get('category'): advanced_filters['category'] = request.args.get('category')
    if request.args.get('year'): advanced_filters['publication_year'] = request.args.get('year')
    
    if advanced_filters:
        results = catalog_service.search_books_advanced(advanced_filters)
        return jsonify(results), 200
    
    if not query:
        # If no query and no filters, return empty or all? Returning empty for now.
        return jsonify([]), 200
        
    results = catalog_service.search_books(query, strategy)
    return jsonify(results), 200
