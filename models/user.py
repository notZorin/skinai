"""
User model — Native MySQL implementation for authentication.
"""

from __future__ import annotations

import pymysql
from flask_login import UserMixin
from werkzeug.security import check_password_hash, generate_password_hash

from extensions import get_db

class User(UserMixin):
    def __init__(self, id, username, email, password_hash):
        self.id = str(id)  # Flask-Login expects a string ID
        self.username = username
        self.email = email
        self.password_hash = password_hash

    @staticmethod
    def get(user_id):
        db = get_db()
        cursor = db.cursor()
        cursor.execute('SELECT * FROM users WHERE id = %s', (user_id,))
        user_data = cursor.fetchone()
        if user_data:
            return User(user_data['id'], user_data['username'], user_data['email'], user_data['password_hash'])
        return None

    @staticmethod
    def get_by_email(email):
        db = get_db()
        cursor = db.cursor()
        cursor.execute('SELECT * FROM users WHERE email = %s', (email,))
        user_data = cursor.fetchone()
        if user_data:
            return User(user_data['id'], user_data['username'], user_data['email'], user_data['password_hash'])
        return None
        
    @staticmethod
    def get_by_username(username):
        db = get_db()
        cursor = db.cursor()
        cursor.execute('SELECT * FROM users WHERE username = %s', (username,))
        user_data = cursor.fetchone()
        if user_data:
            return User(user_data['id'], user_data['username'], user_data['email'], user_data['password_hash'])
        return None

    @staticmethod
    def create(username, email, password):
        db = get_db()
        password_hash = generate_password_hash(password)
        try:
            cursor = db.cursor()
            cursor.execute(
                'INSERT INTO users (username, email, password_hash) VALUES (%s, %s, %s)',
                (username, email, password_hash)
            )
            db.commit()
            return True
        except pymysql.err.IntegrityError:
            return False

    def check_password(self, password: str) -> bool:
        """Verify a plaintext password against the stored hash."""
        return check_password_hash(self.password_hash, password)
