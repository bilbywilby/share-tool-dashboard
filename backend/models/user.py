"""SQLAlchemy User model with hashed password."""
from sqlalchemy import Column, Integer, String, Boolean
from database import Base

class User(Base):
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, index=True, nullable=False)
    email = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)  # Now stores bcrypt hash
    jwt_secret = Column(String, unique=True, index=True, nullable=True)  # JWT secret per user
    is_active = Column(Boolean, default=True)
    created_at = Column(String, nullable=False, default=lambda: "")  # ISO timestamp
