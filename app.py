from flask import Flask, render_template, request, redirect, url_for, session, flash
import os
from models import db, User, Task
from routes.auth_routes import auth_bp
from routes.task_routes import task_bp
from routes.admin_routes import admin_bp

from flask_wtf import CSRFProtect

import secrets
from werkzeug.security import generate_password_hash

from dotenv import load_dotenv

app = Flask(__name__)

load_dotenv()
app.secret_key = os.getenv("SECRET_KEY")

app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///task_management.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db.init_app(app)


app.register_blueprint(auth_bp)
app.register_blueprint(task_bp)
app.register_blueprint(admin_bp)


csrf = CSRFProtect(app)

@app.route('/')
def index():
    if 'user_id' in session:
        return redirect(url_for('task_bp.dashboard'))
    return redirect(url_for('auth_bp.login'))


@app.before_request
def create_tables():
    with app.app_context():
        db.create_all()

        admin = User.query.filter_by(username='admin').first()

        if not admin:
            admin_password = secrets.token_urlsafe(16)

            admin = User(username='admin', password=generate_password_hash(admin_password), is_admin=True)

            db.session.add(admin)
            db.session.commit()

            print(f"Temporary Admin Password: {admin_password}") #delete the task_management database and launch the app to get your temporary admin credentials.

if __name__ == '__main__':
    app.run()