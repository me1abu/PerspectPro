"""
Authentication Module for PerspectPro
Handles user registration, login, and session management
"""

import os
import json
from pathlib import Path
from flask_login import UserMixin
from flask_bcrypt import Bcrypt

bcrypt = Bcrypt()

# User data storage (JSON file - for production, use a proper database)
USERS_FILE = Path('data/users.json')


class User(UserMixin):
    """User model for Flask-Login"""
    
    def __init__(self, id, username, email, password_hash, is_admin=False):
        self.id = id
        self.username = username
        self.email = email
        self.password_hash = password_hash
        self.is_admin = is_admin
    
    def check_password(self, password):
        """Verify password against hash"""
        return bcrypt.check_password_hash(self.password_hash, password)
    
    def to_dict(self):
        """Convert user to dictionary for storage"""
        return {
            'id': self.id,
            'username': self.username,
            'email': self.email,
            'password_hash': self.password_hash,
            'is_admin': self.is_admin
        }
    
    @staticmethod
    def from_dict(data):
        """Create user from dictionary"""
        return User(
            id=data['id'],
            username=data['username'],
            email=data['email'],
            password_hash=data['password_hash'],
            is_admin=data.get('is_admin', False)
        )


class UserManager:
    """Manages user data persistence and operations"""
    
    def __init__(self):
        self._ensure_data_dir()
        self._load_users()
    
    def _ensure_data_dir(self):
        """Create data directory if it doesn't exist"""
        USERS_FILE.parent.mkdir(parents=True, exist_ok=True)
        if not USERS_FILE.exists():
            self._save_users({})
    
    def _load_users(self):
        """Load users from JSON file"""
        try:
            with open(USERS_FILE, 'r') as f:
                self._users = json.load(f)
        except (json.JSONDecodeError, FileNotFoundError):
            self._users = {}
    
    def _save_users(self, users=None):
        """Save users to JSON file"""
        if users is not None:
            self._users = users
        with open(USERS_FILE, 'w') as f:
            json.dump(self._users, f, indent=2)
    
    def get_user_by_id(self, user_id):
        """Get user by ID"""
        user_data = self._users.get(str(user_id))
        if user_data:
            return User.from_dict(user_data)
        return None
    
    def get_user_by_username(self, username):
        """Get user by username"""
        for user_data in self._users.values():
            if user_data['username'].lower() == username.lower():
                return User.from_dict(user_data)
        return None
    
    def get_user_by_email(self, email):
        """Get user by email"""
        for user_data in self._users.values():
            if user_data['email'].lower() == email.lower():
                return User.from_dict(user_data)
        return None
    
    def create_user(self, username, email, password, is_admin=False):
        """Create a new user"""
        # Check if username or email already exists
        if self.get_user_by_username(username):
            raise ValueError('Username already exists')
        if self.get_user_by_email(email):
            raise ValueError('Email already registered')
        
        # Generate user ID
        user_id = str(len(self._users) + 1)
        
        # Hash password
        password_hash = bcrypt.generate_password_hash(password).decode('utf-8')
        
        # Create user
        user = User(
            id=user_id,
            username=username,
            email=email,
            password_hash=password_hash,
            is_admin=is_admin
        )
        
        # Save user
        self._users[user_id] = user.to_dict()
        self._save_users()
        
        return user
    
    def authenticate(self, username_or_email, password):
        """Authenticate user by username/email and password"""
        # Try to find user by username first, then email
        user = self.get_user_by_username(username_or_email)
        if not user:
            user = self.get_user_by_email(username_or_email)
        
        if user and user.check_password(password):
            return user
        return None
    
    def update_password(self, user_id, new_password):
        """Update user's password"""
        if str(user_id) in self._users:
            password_hash = bcrypt.generate_password_hash(new_password).decode('utf-8')
            self._users[str(user_id)]['password_hash'] = password_hash
            self._save_users()
            return True
        return False
    
    def delete_user(self, user_id):
        """Delete a user"""
        if str(user_id) in self._users:
            del self._users[str(user_id)]
            self._save_users()
            return True
        return False
    
    def get_all_users(self):
        """Get all users (for admin)"""
        return [User.from_dict(data) for data in self._users.values()]
    
    def user_count(self):
        """Get total number of users"""
        return len(self._users)


# Global user manager instance
user_manager = UserManager()


def init_auth(app):
    """Initialize authentication for Flask app"""
    from flask_login import LoginManager
    
    # Initialize bcrypt with app
    bcrypt.init_app(app)
    
    # Initialize login manager
    login_manager = LoginManager()
    login_manager.init_app(app)
    login_manager.login_view = 'login'
    login_manager.login_message = 'Please log in to access this page.'
    login_manager.login_message_category = 'info'
    
    @login_manager.user_loader
    def load_user(user_id):
        return user_manager.get_user_by_id(user_id)
    
    # Create default admin user if no users exist
    if user_manager.user_count() == 0:
        try:
            user_manager.create_user(
                username='admin',
                email='admin@perspectpro.local',
                password='admin123',  # Change this in production!
                is_admin=True
            )
            print("✓ Created default admin user (username: admin, password: admin123)")
        except Exception as e:
            print(f"Warning: Could not create default admin: {e}")
    
    return login_manager
