import os
from flask import Flask, render_template, jsonify
from flask_login import LoginManager
from flask_cors import CORS

from models import db, Admin
from auth import auth_bp
from opportunities import opportunities_bp

app = Flask(__name__, static_folder='static', template_folder='templates')
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'replace-with-secure-random-key')
app.config['SQLALCHEMY_DATABASE_URI'] = os.environ.get('DATABASE_URL', 'sqlite:///certifyme.db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db.init_app(app)

login_manager = LoginManager(app)
login_manager.login_view = None  # API returns 401 for unauthenticated requests


@login_manager.user_loader
def load_user(user_id):
    return Admin.query.get(int(user_id))


@login_manager.unauthorized_handler
def unauthorized():
    return jsonify(success=False, error='Authentication required.'), 401


CORS(app, supports_credentials=True, origins=['http://localhost:5000', 'http://127.0.0.1:5000'])

app.register_blueprint(auth_bp)
app.register_blueprint(opportunities_bp)


@app.route('/')
def index():
    return render_template('admin.html')


if __name__ == '__main__':
    debug = os.environ.get('FLASK_DEBUG', 'false').lower() == 'true'
    with app.app_context():
        db.create_all()
    app.run(debug=debug, port=5000)
