"""
Perspective Correction Web Application
Flask backend for real estate photo perspective correction
With user authentication
"""

import os
import uuid
import zipfile
import shutil
import secrets
from pathlib import Path
from functools import wraps
from flask import Flask, request, jsonify, render_template, send_file, redirect, url_for, flash
from flask_login import login_user, logout_user, login_required, current_user
from werkzeug.utils import secure_filename
from perspective_correction import PerspectiveCorrector
from auth import init_auth, user_manager, bcrypt

app = Flask(__name__)

# Configuration
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', secrets.token_hex(32))
UPLOAD_FOLDER = Path('static/uploads')
OUTPUT_FOLDER = Path('static/outputs')
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'webp'}
MAX_CONTENT_LENGTH = 50 * 1024 * 1024  # 50MB max

app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['OUTPUT_FOLDER'] = OUTPUT_FOLDER
app.config['MAX_CONTENT_LENGTH'] = MAX_CONTENT_LENGTH

# Ensure directories exist
UPLOAD_FOLDER.mkdir(parents=True, exist_ok=True)
OUTPUT_FOLDER.mkdir(parents=True, exist_ok=True)

# Initialize authentication
init_auth(app)

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def generate_session_id():
    return str(uuid.uuid4())[:8]

def admin_required(f):
    """Decorator for admin-only routes"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated or not current_user.is_admin:
            flash('Admin access required.', 'error')
            return redirect(url_for('index'))
        return f(*args, **kwargs)
    return decorated_function


# ========================================
# Authentication Routes
# ========================================

@app.route('/login', methods=['GET', 'POST'])
def login():
    """User login page"""
    if current_user.is_authenticated:
        return redirect(url_for('index'))
    
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '')
        remember = request.form.get('remember', False)
        
        if not username or not password:
            flash('Please enter both username and password.', 'error')
            return render_template('login.html')
        
        user = user_manager.authenticate(username, password)
        
        if user:
            login_user(user, remember=bool(remember))
            next_page = request.args.get('next')
            flash(f'Welcome back, {user.username}!', 'success')
            return redirect(next_page or url_for('index'))
        else:
            flash('Invalid username or password.', 'error')
    
    return render_template('login.html')


@app.route('/register', methods=['GET', 'POST'])
def register():
    """User registration page"""
    if current_user.is_authenticated:
        return redirect(url_for('index'))
    
    # Check if registration is allowed (can be disabled)
    allow_registration = os.environ.get('ALLOW_REGISTRATION', 'true').lower() == 'true'
    if not allow_registration:
        flash('Registration is currently disabled.', 'error')
        return redirect(url_for('login'))
    
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        email = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '')
        confirm_password = request.form.get('confirm_password', '')
        
        # Validation
        errors = []
        
        if len(username) < 3:
            errors.append('Username must be at least 3 characters.')
        if len(username) > 20:
            errors.append('Username must be 20 characters or less.')
        if not username.isalnum():
            errors.append('Username must contain only letters and numbers.')
        
        if '@' not in email or '.' not in email:
            errors.append('Please enter a valid email address.')
        
        if len(password) < 6:
            errors.append('Password must be at least 6 characters.')
        
        if password != confirm_password:
            errors.append('Passwords do not match.')
        
        if errors:
            for error in errors:
                flash(error, 'error')
            return render_template('register.html')
        
        # Create user
        try:
            user = user_manager.create_user(username, email, password)
            login_user(user)
            flash('Account created successfully!', 'success')
            return redirect(url_for('index'))
        except ValueError as e:
            flash(str(e), 'error')
    
    return render_template('register.html')


@app.route('/logout')
@login_required
def logout():
    """User logout"""
    logout_user()
    flash('You have been logged out.', 'info')
    return redirect(url_for('login'))


@app.route('/profile', methods=['GET', 'POST'])
@login_required
def profile():
    """User profile page"""
    if request.method == 'POST':
        action = request.form.get('action')
        
        if action == 'change_password':
            current_password = request.form.get('current_password', '')
            new_password = request.form.get('new_password', '')
            confirm_password = request.form.get('confirm_password', '')
            
            if not current_user.check_password(current_password):
                flash('Current password is incorrect.', 'error')
            elif len(new_password) < 6:
                flash('New password must be at least 6 characters.', 'error')
            elif new_password != confirm_password:
                flash('New passwords do not match.', 'error')
            else:
                user_manager.update_password(current_user.id, new_password)
                flash('Password updated successfully.', 'success')
    
    return render_template('profile.html')


# ========================================
# Admin Routes
# ========================================

@app.route('/admin/users')
@login_required
@admin_required
def admin_users():
    """Admin user management page"""
    users = user_manager.get_all_users()
    return render_template('admin_users.html', users=users)


@app.route('/admin/users/<user_id>/delete', methods=['POST'])
@login_required
@admin_required
def admin_delete_user(user_id):
    """Delete a user (admin only)"""
    if str(user_id) == str(current_user.id):
        flash('You cannot delete your own account.', 'error')
    else:
        if user_manager.delete_user(user_id):
            flash('User deleted successfully.', 'success')
        else:
            flash('User not found.', 'error')
    return redirect(url_for('admin_users'))


@app.route('/admin/users/<user_id>/toggle-admin', methods=['POST'])
@login_required
@admin_required
def admin_toggle_admin(user_id):
    """Toggle admin status for a user"""
    if str(user_id) == str(current_user.id):
        flash('You cannot modify your own admin status.', 'error')
    else:
        user = user_manager.get_user_by_id(user_id)
        if user:
            user_manager._users[str(user_id)]['is_admin'] = not user.is_admin
            user_manager._save_users()
            status = 'granted' if not user.is_admin else 'revoked'
            flash(f'Admin access {status} for {user.username}.', 'success')
        else:
            flash('User not found.', 'error')
    return redirect(url_for('admin_users'))


# ========================================
# Main Application Routes
# ========================================

@app.route('/')
@login_required
def index():
    """Main application page"""
    return render_template('index.html')


@app.route('/api/correct-single', methods=['POST'])
@login_required
def correct_single():
    """Process a single image for perspective correction"""
    if 'image' not in request.files:
        return jsonify({'error': 'No image provided'}), 400
    
    file = request.files['image']
    if file.filename == '':
        return jsonify({'error': 'No image selected'}), 400
    
    if not allowed_file(file.filename):
        return jsonify({'error': 'Invalid file type. Allowed: PNG, JPG, JPEG, WEBP'}), 400
    
    try:
        # Get parameters
        method = request.form.get('method', 'auto')
        sensitivity = int(request.form.get('sensitivity', 50))
        correct_distortion = request.form.get('correct_distortion', 'true').lower() == 'true'
        auto_crop = request.form.get('auto_crop', 'true').lower() == 'true'
        distortion_k1 = float(request.form.get('distortion_k1', -0.2))
        
        # Save uploaded file with original name
        original_filename = secure_filename(file.filename)
        session_id = f"{current_user.id}_{generate_session_id()}"
        
        # Create session folders
        session_upload = UPLOAD_FOLDER / session_id
        session_output = OUTPUT_FOLDER / session_id
        session_upload.mkdir(exist_ok=True)
        session_output.mkdir(exist_ok=True)
        
        input_path = session_upload / original_filename
        output_path = session_output / original_filename
        
        file.save(str(input_path))
        
        # Process image
        corrector = PerspectiveCorrector()
        corrector.process(
            image_path=str(input_path),
            output_path=str(output_path),
            method=method,
            sensitivity=sensitivity,
            correct_distortion=correct_distortion,
            distortion_k1=distortion_k1,
            auto_crop=auto_crop
        )
        
        return jsonify({
            'success': True,
            'original': f'/static/uploads/{session_id}/{original_filename}',
            'corrected': f'/static/outputs/{session_id}/{original_filename}',
            'filename': original_filename,
            'session_id': session_id
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/correct-batch', methods=['POST'])
@login_required
def correct_batch():
    """Process multiple images for perspective correction"""
    if 'images' not in request.files:
        return jsonify({'error': 'No images provided'}), 400
    
    files = request.files.getlist('images')
    if not files or all(f.filename == '' for f in files):
        return jsonify({'error': 'No images selected'}), 400
    
    try:
        # Get parameters
        method = request.form.get('method', 'auto')
        sensitivity = int(request.form.get('sensitivity', 50))
        correct_distortion = request.form.get('correct_distortion', 'true').lower() == 'true'
        auto_crop = request.form.get('auto_crop', 'true').lower() == 'true'
        distortion_k1 = float(request.form.get('distortion_k1', -0.2))
        
        session_id = f"{current_user.id}_{generate_session_id()}"
        
        # Create session folders
        session_upload = UPLOAD_FOLDER / session_id
        session_output = OUTPUT_FOLDER / session_id
        session_upload.mkdir(exist_ok=True)
        session_output.mkdir(exist_ok=True)
        
        results = []
        corrector = PerspectiveCorrector()
        
        for file in files:
            if file.filename == '' or not allowed_file(file.filename):
                continue
            
            original_filename = secure_filename(file.filename)
            input_path = session_upload / original_filename
            output_path = session_output / original_filename
            
            file.save(str(input_path))
            
            try:
                corrector.process(
                    image_path=str(input_path),
                    output_path=str(output_path),
                    method=method,
                    sensitivity=sensitivity,
                    correct_distortion=correct_distortion,
                    distortion_k1=distortion_k1,
                    auto_crop=auto_crop
                )
                
                results.append({
                    'filename': original_filename,
                    'status': 'success',
                    'original': f'/static/uploads/{session_id}/{original_filename}',
                    'corrected': f'/static/outputs/{session_id}/{original_filename}'
                })
            except Exception as e:
                results.append({
                    'filename': original_filename,
                    'status': 'error',
                    'error': str(e)
                })
        
        return jsonify({
            'success': True,
            'session_id': session_id,
            'results': results,
            'total': len(results),
            'successful': sum(1 for r in results if r['status'] == 'success')
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/download/<session_id>/<filename>')
@login_required
def download_single(session_id, filename):
    """Download a single corrected image"""
    # Security: verify session belongs to current user or user is admin
    if not session_id.startswith(f"{current_user.id}_") and not current_user.is_admin:
        return jsonify({'error': 'Access denied'}), 403
    
    file_path = OUTPUT_FOLDER / session_id / filename
    if file_path.exists():
        return send_file(str(file_path), as_attachment=True, download_name=filename)
    return jsonify({'error': 'File not found'}), 404


@app.route('/api/download-batch/<session_id>')
@login_required
def download_batch(session_id):
    """Download all corrected images as a ZIP file"""
    # Security: verify session belongs to current user or user is admin
    if not session_id.startswith(f"{current_user.id}_") and not current_user.is_admin:
        return jsonify({'error': 'Access denied'}), 403
    
    session_output = OUTPUT_FOLDER / session_id
    if not session_output.exists():
        return jsonify({'error': 'Session not found'}), 404
    
    # Create ZIP file
    zip_path = OUTPUT_FOLDER / f'{session_id}_corrected.zip'
    with zipfile.ZipFile(str(zip_path), 'w', zipfile.ZIP_DEFLATED) as zipf:
        for file in session_output.iterdir():
            if file.is_file() and file.suffix.lower() in ['.jpg', '.jpeg', '.png', '.webp']:
                zipf.write(str(file), file.name)
    
    return send_file(
        str(zip_path),
        as_attachment=True,
        download_name=f'corrected_photos_{session_id}.zip'
    )


@app.route('/api/cleanup/<session_id>', methods=['DELETE'])
@login_required
def cleanup_session(session_id):
    """Clean up session files"""
    # Security: verify session belongs to current user or user is admin
    if not session_id.startswith(f"{current_user.id}_") and not current_user.is_admin:
        return jsonify({'error': 'Access denied'}), 403
    
    try:
        session_upload = UPLOAD_FOLDER / session_id
        session_output = OUTPUT_FOLDER / session_id
        zip_file = OUTPUT_FOLDER / f'{session_id}_corrected.zip'
        
        if session_upload.exists():
            shutil.rmtree(str(session_upload))
        if session_output.exists():
            shutil.rmtree(str(session_output))
        if zip_file.exists():
            zip_file.unlink()
            
        return jsonify({'success': True})
    except Exception as e:
        return jsonify({'error': str(e)}), 500


if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
