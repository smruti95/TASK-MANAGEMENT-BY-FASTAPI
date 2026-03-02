from sqlalchemy import Column, Integer, String, Boolean
from sqlalchemy.orm import relationship
from app.database import Base

class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String)
    email = Column(String, unique=True, index=True)
    password = Column(String)
    role = Column(String, default="Employee")  # Admin / Manager / Employee
    is_active = Column(Boolean, default=True)
    # Relationships
    projects = relationship("Project", back_populates="creator")
    tasks = relationship("Task", back_populates="assignee")