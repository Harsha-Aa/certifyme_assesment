from datetime import datetime, timedelta

from flask import Blueprint, request, jsonify, session
from flask_login import login_user, logout_user, login_required, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from itsdangerous import URLSafeTimedSerializer, BadSignature, SignatureExpired

from models import db, Admin, PasswordResetToken

auth_bp = Blueprint('auth', __name__, url_prefix='/api/auth')

def _is_valid_email(email: str) -> bool:
    if not email or len(email) > 254:
        return False
    at_pos = email.find('@')
    if at_pos <= 0 or at_pos >= len(email) - 1:
        return False
    domain = email[at_pos + 1:]
    dot_pos = domain.rfind('.')
    return dot_pos > 0 and dot_pos < len(domain) - 1


def _get_serializer():
    from flask import current_app
    return URLSafeTimedSerializer(current_app.config['SECRET_KEY'])


# ---------------------------------------------------------------------------
# POST /api/auth/signup
# ---------------------------------------------------------------------------
@auth_bp.route('/signup', methods=['POST'])
def signup():
    data = request.get_json(silent=True) or {}

    full_name = (data.get('full_name') or '').strip()
    email = (data.get('email') or '').strip().lower()
    password = data.get('password') or ''
    confirm_password = data.get('confirm_password') or ''

    if not full_name or not email or not password or not confirm_password:
        return jsonify(success=False, error='All fields are required.'), 400

    if not _is_valid_email(email):
        return jsonify(success=False, error='Invalid email format.'), 400

    if len(password) < 8:
        return jsonify(success=False, error='Password must be at least 8 characters.'), 400

    if password != confirm_password:
        return jsonify(success=False, error='Passwords do not match.'), 400

    if Admin.query.filter_by(email=email).first():
        return jsonify(success=False, error='Email already in use.'), 409

    admin = Admin(
        full_name=full_name,
        email=email,
        password_hash=generate_password_hash(password),
    )
    db.session.add(admin)
    db.session.commit()

    return jsonify(success=True, message='Account created'), 201


# ---------------------------------------------------------------------------
# POST /api/auth/login
# ---------------------------------------------------------------------------
@auth_bp.route('/login', methods=['POST'])
def login():
    data = request.get_json(silent=True) or {}

    email = (data.get('email') or '').strip().lower()
    password = data.get('password') or ''
    remember_me = bool(data.get('remember_me'))

    if not email or not password:
        return jsonify(success=False, error='Invalid email or password.'), 401

    admin = Admin.query.filter_by(email=email).first()
    if not admin or not check_password_hash(admin.password_hash, password):
        return jsonify(success=False, error='Invalid email or password.'), 401

    session.permanent = remember_me
    login_user(admin, remember=remember_me)

    return jsonify(
        success=True,
        admin={'id': admin.id, 'full_name': admin.full_name, 'email': admin.email},
    ), 200


# ---------------------------------------------------------------------------
# POST /api/auth/logout
# ---------------------------------------------------------------------------
@auth_bp.route('/logout', methods=['POST'])
@login_required
def logout():
    logout_user()
    return jsonify(success=True), 200


# ---------------------------------------------------------------------------
# POST /api/auth/forgot-password
# ---------------------------------------------------------------------------
@auth_bp.route('/forgot-password', methods=['POST'])
def forgot_password():
    data = request.get_json(silent=True) or {}
    email = (data.get('email') or '').strip().lower()

    admin = Admin.query.filter_by(email=email).first()
    if admin:
        s = _get_serializer()
        raw_token = s.dumps(admin.id, salt='password-reset')

        # Invalidate any previous unused tokens for this admin
        PasswordResetToken.query.filter_by(admin_id=admin.id, used=False).delete()

        prt = PasswordResetToken(
            admin_id=admin.id,
            token=raw_token,
            expires_at=datetime.utcnow() + timedelta(hours=1),
        )
        db.session.add(prt)
        db.session.commit()

    return jsonify(
        success=True,
        message='If that email exists, a reset link has been sent.',
    ), 200


# ---------------------------------------------------------------------------
# GET /api/auth/reset-password/<token>
# ---------------------------------------------------------------------------
@auth_bp.route('/reset-password/<token>', methods=['GET'])
def reset_password_get(token):
    record = PasswordResetToken.query.filter_by(token=token).first()
    if not record or record.used or record.expires_at < datetime.utcnow():
        return jsonify(success=False, error='Reset link is invalid or has expired.'), 400
    return jsonify(success=True, message='Token valid'), 200


# ---------------------------------------------------------------------------
# POST /api/auth/reset-password/<token>
# ---------------------------------------------------------------------------
@auth_bp.route('/reset-password/<token>', methods=['POST'])
def reset_password_post(token):
    record = PasswordResetToken.query.filter_by(token=token).first()
    if not record or record.used or record.expires_at < datetime.utcnow():
        return jsonify(success=False, error='Reset link is invalid or has expired.'), 400

    data = request.get_json(silent=True) or {}
    password = data.get('password') or ''
    confirm_password = data.get('confirm_password') or ''

    if not password or len(password) < 8:
        return jsonify(success=False, error='Password must be at least 8 characters.'), 400

    if password != confirm_password:
        return jsonify(success=False, error='Passwords do not match.'), 400

    admin = Admin.query.get(record.admin_id)
    admin.password_hash = generate_password_hash(password)
    record.used = True
    db.session.commit()

    return jsonify(success=True, message='Password reset successful.'), 200


# ---------------------------------------------------------------------------
# GET /api/auth/me
# ---------------------------------------------------------------------------
@auth_bp.route('/me', methods=['GET'])
def me():
    if not current_user.is_authenticated:
        return jsonify(success=False), 401
    return jsonify(
        success=True,
        admin={
            'id': current_user.id,
            'full_name': current_user.full_name,
            'email': current_user.email,
        },
    ), 200
