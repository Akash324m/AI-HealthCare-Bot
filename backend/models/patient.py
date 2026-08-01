from sqlalchemy import Column, Integer, String, Date, Float, ForeignKey
from sqlalchemy.orm import relationship
from database.database import Base

class Patient(Base):
    __tablename__ = "patients"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), unique=True)
    name = Column(String, index=True)
    dob = Column(Date)
    gender = Column(String)
    blood_group = Column(String)
    height = Column(Float)
    weight = Column(Float)
    allergies = Column(String)
    conditions = Column(String)
    medications = Column(String)
    emergency_contact = Column(String)

    user = relationship("User", backref="patient")
