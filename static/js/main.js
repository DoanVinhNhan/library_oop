// Main JS - Enhanced for Premium UI

document.addEventListener('DOMContentLoaded', () => {
    // Note: checkAuth is legacy for hiding UI via JS.
    // Real security is handled by Jinja2 (Serverside) and API decorators (403).
    checkAuth();

    // Login Handling
    const loginForm = document.getElementById('loginForm');
    if (loginForm) {
        loginForm.addEventListener('submit', async (e) => {
            e.preventDefault();
            const username = document.getElementById('username').value;
            const password = document.getElementById('password').value;

            try {
                // Simulate network delay for effect
                const btn = loginForm.querySelector('button');
                const origText = btn.innerText;
                btn.innerText = 'Authenticating...';

                const res = await apiCall('/auth/login', 'POST', { username, password });

                if (res.session_id) {
                    localStorage.setItem('session_id', res.session_id);
                    // Force refresh to let Jinja render different links
                    window.location.reload();
                }
            } catch (err) {
                showAlert(err.message || 'Login failed', 'error');
                if (btn) btn.innerText = origText;
            }
        });
    }

    // Logout
    const logoutBtn = document.getElementById('logoutBtn');
    if (logoutBtn) {
        logoutBtn.addEventListener('click', (e) => {
            e.preventDefault();
            document.cookie = 'session_id=; path=/; max-age=0';
            localStorage.removeItem('session_id');
            window.location.href = '/';
        });
    }
});

function getCookie(name) {
    const value = `; ${document.cookie}`;
    const parts = value.split(`; ${name}=`);
    if (parts.length === 2) return parts.pop().split(';').shift();
}

function checkAuth() {
    const role = getCookie('user_role');
    if (role && (role === 'ADMIN' || role === 'LIBRARIAN')) {
        document.querySelectorAll('.staff-only').forEach(el => el.style.display = 'block');
    }
}

async function apiCall(endpoint, method = 'GET', body = null) {
    const opts = {
        method,
        headers: {
            'Content-Type': 'application/json'
        }
    };
    if (body) opts.body = JSON.stringify(body);

    const res = await fetch(endpoint, opts);
    const data = await res.json();

    if (!res.ok) {
        if (res.status === 401 || res.status === 403) {
            showAlert('Session expired or unauthorized. Redirecting...', 'error');
            setTimeout(() => window.location.href = '/', 2000);
        }
        throw new Error(data.error || 'API Error');
    }
    return data;
}

function showAlert(msg, type = 'info') {
    const box = document.getElementById('alert-box');
    if (!box) return alert(msg); // Fallback

    box.innerHTML = `<ion-icon name="information-circle"></ion-icon> ${msg}`;

    // Reset classes
    box.className = 'alert animate-fade-in';
    if (type === 'error') box.style.background = 'var(--danger)';
    else box.style.background = 'var(--success)';

    box.style.display = 'flex';
    box.style.alignItems = 'center';
    box.style.gap = '0.5rem';

    setTimeout(() => box.style.display = 'none', 4000);
}

// ========================
// Catalog Functions
// ========================
async function searchBooks() {
    const q = document.getElementById('searchQuery').value;
    const type = document.getElementById('searchStrategy').value;
    const container = document.getElementById('results');

    container.innerHTML = '<div style="text-align:center; width:100%;"><ion-icon name="reload" class="spin"></ion-icon> Searching...</div>';

    try {
        const results = await apiCall(`/catalog/search?q=${q}&by=${type}`);
        container.innerHTML = '';
        if (results.length === 0) {
            container.innerHTML = '<p style="grid-column:1/-1; text-align:center;">No books found matching your criteria.</p>';
            return;
        }

        results.forEach(book => {
            const availClass = book.available_copies > 0 ? 'badge-success' : 'badge-danger';

            // Cover image or placeholder
            const coverHtml = book.cover_image_url
                ? `<img src="${book.cover_image_url}" alt="${book.title}" style="width:100%; height:200px; object-fit:cover; border-radius:8px 8px 0 0;" onerror="this.style.display='none'; this.nextElementSibling.style.display='flex';">
                   <div class="book-cover-placeholder" style="display:none;"><ion-icon name="book"></ion-icon></div>`
                : `<div class="book-cover-placeholder"><ion-icon name="book"></ion-icon></div>`;

            // Category badge
            const categoryBadge = book.category
                ? `<span class="badge" style="background: var(--primary-color); color: white; font-size: 0.75rem; padding: 0.25rem 0.5rem; margin-bottom: 0.5rem; display: inline-block;">${book.category}</span>`
                : '';

            // Description preview
            const description = book.description
                ? `<p class="text-muted" style="font-size: 0.85rem; line-height: 1.4; margin: 0.5rem 0; display: -webkit-box; -webkit-line-clamp: 2; -webkit-box-orient: vertical; overflow: hidden;">${book.description}</p>`
                : '';

            // Metadata line
            const metadata = [];
            if (book.publication_year) metadata.push(book.publication_year);
            if (book.pages) metadata.push(`${book.pages} pages`);
            if (book.language && book.language !== 'Vietnamese') metadata.push(book.language);
            const metadataHtml = metadata.length > 0
                ? `<div class="text-muted" style="font-size: 0.8rem; margin-top: 0.5rem;">${metadata.join(' • ')}</div>`
                : '';

            let html = `
                <div class="book-card-premium">
                    ${coverHtml}
                    <div class="book-info">
                        ${categoryBadge}
                        <div class="book-title">${book.title}</div>
                        <div class="book-author">${book.author}</div>
                        ${description}
                        ${metadataHtml}
                        <div style="margin-top:0.5rem;">
                            <small class="text-muted">ISBN: ${book.isbn || 'N/A'}</small>
                        </div>
                        <a href="/ui/catalog/${book.id}" class="btn btn-primary" style="margin-top:0.75rem; width:100%; text-align:center;">View Details</a>
            `;

            // Add Copy Button for Staff
            const role = getCookie('user_role');
            if (role && (role === 'ADMIN' || role === 'LIBRARIAN')) {
                html += `
                    <button onclick="openAddCopyModal(${book.id}, '${book.title.replace(/'/g, "\\'")}');" class="btn btn-sm btn-secondary" style="margin-top:0.5rem; width:100%;">
                        <ion-icon name="add-circle"></ion-icon> Add Copy
                    </button>
                 `;
            }

            html += `
                    </div>
                </div>
            `;
            container.innerHTML += html;
        });
    } catch (err) {
        showAlert(err.message, 'error');
    }
}

// Add Copy Modal Logic
let currentBiblioId = null;

function openAddCopyModal(biblioId, title) {
    currentBiblioId = biblioId;
    document.getElementById('addCopyTitle').innerText = title;
    document.getElementById('newCopyBarcode').value = '';
    document.getElementById('addCopyModal').style.display = 'flex';
}

function closeAddCopyModal() {
    document.getElementById('addCopyModal').style.display = 'none';
    currentBiblioId = null;
}

async function submitAddCopy() {
    const barcode = document.getElementById('newCopyBarcode').value;
    if (!barcode) return showAlert('Barcode is required', 'error');

    try {
        const res = await apiCall(`/catalog/${currentBiblioId}/items`, 'POST', { barcode: barcode });
        showAlert('Copy added successfully', 'success');
        closeAddCopyModal();
    } catch (err) {
        showAlert(err.message, 'error');
    }
}

async function addBook(e) {
    if (e) e.preventDefault();
    const title = document.getElementById('newTitle').value;
    const author = document.getElementById('newAuthor').value;
    const isbn = document.getElementById('newIsbn').value;

    try {
        await apiCall('/catalog/biblio', 'POST', { title, author, isbn });
        showAlert('Book added successfully to library', 'success');
        document.getElementById('addBookForm').reset();
    } catch (err) {
        showAlert(err.message, 'error');
    }
}

async function uploadImport(input) {
    const file = input.files[0];
    if (!file) return;

    const formData = new FormData();
    formData.append('file', file);

    // Show spinner or message
    showAlert('Uploading and processing file...', 'info');

    try {
        const res = await fetch('/catalog/import', { method: 'POST', body: formData });
        const data = await res.json();

        if (!res.ok) throw new Error(data.error || 'Import failed');

        showAlert(`Success! ${data.message}`, 'success');
        input.value = '';
        setTimeout(() => window.location.reload(), 2000);
    } catch (err) {
        showAlert(err.message, 'error');
        input.value = '';
    }
}

// ========================
// Circulation Functions
// ========================
function showTab(tabId) {
    document.querySelectorAll('.tab-content').forEach(el => el.style.display = 'none');
    document.getElementById(tabId).style.display = 'block';
}

async function performCheckout() {
    const memberId = document.getElementById('co_memberId').value;
    const barcode = document.getElementById('co_barcode').value;
    const sumBox = document.getElementById('checkoutSummary');

    sumBox.innerText = 'Processing loan...';

    try {
        const res = await apiCall('/circulation/checkout', 'POST', { member_id: memberId, barcode });
        sumBox.innerText = `Success! Loan ID: ${res.loan_id}. Due Date: ${res.due_date}`;
        sumBox.style.color = 'var(--success)';
        showAlert('Book checked out successfully!', 'success');
    } catch (err) {
        sumBox.innerText = `Error: ${err.message}`;
        sumBox.style.color = 'var(--danger)';
        showAlert(err.message, 'error');
    }
}

async function performCheckin() {
    const barcode = document.getElementById('ci_barcode').value;
    try {
        const res = await apiCall('/circulation/checkin', 'POST', { barcode });
        let msg = 'Returned Successfully.';
        if (res.details.fine > 0) msg += ` FINE INCURRED: $${res.details.fine}`;
        showAlert(msg, res.details.fine > 0 ? 'info' : 'success');
        document.getElementById('ci_barcode').value = '';
    } catch (err) {
        showAlert(err.message, 'error');
    }
}

// ========================
// Admin Functions
// ========================
function downloadReport() {
    // Direct link trigger
    window.location.href = '/admin/report/top-books';
}

async function uploadSync() {
    const fileInput = document.getElementById('syncFile');
    const file = fileInput.files[0];
    if (!file) return showAlert('Please select a file first', 'error');

    const formData = new FormData();
    formData.append('file', file);

    try {
        const res = await fetch('/admin/sync', {
            method: 'POST',
            body: formData
        });
        const data = await res.json();

        if (!res.ok) throw new Error(data.error || 'Upload failed');
        showAlert(data.message, 'success');
    } catch (err) {
        showAlert(err.message, 'error');
    }
}

async function renewBook(loanId) {
    if (!confirm('Are you sure you want to renew this book?')) return;

    try {
        const res = await apiCall('/circulation/renew', 'POST', { loan_id: loanId });
        showAlert(`Book renewed! New due date: ${res.new_due_date}`, 'success');
        setTimeout(() => window.location.reload(), 1500);
    } catch (err) {
        showAlert(err.message, 'error');
    }
}

async function forgotPassword(e) {
    if (e) e.preventDefault();
    const email = prompt("Enter your registered email address:");
    if (!email) return;

    try {
        showAlert("Sending password reset instructions...", 'info');
        const res = await apiCall('/auth/forgot-password', 'POST', { email });
        showAlert(res.message, 'success');
    } catch (err) {
        showAlert(err.message || 'Failed to send reset email', 'error');
    }
}

async function changePassword() {
    const currentPw = prompt("Enter current password:");
    if (!currentPw) return;

    const newPw = prompt("Enter new password:");
    if (!newPw) return;

    const confirmPw = prompt("Confirm new password:");
    if (confirmPw !== newPw) {
        showAlert("Passwords do not match!", 'error');
        return;
    }

    try {
        showAlert("Updating password...", 'info');
        const res = await apiCall('/users/change-password', 'POST', {
            current_password: currentPw,
            new_password: newPw
        });
        showAlert(res.message, 'success');
    } catch (err) {
        showAlert(err.message || 'Failed to change password', 'error');
    }
}
