from sqlalchemy import Column,Integer,String,Boolean
from app.database import Base

class Vehicle(Base):
    __tablename__ = "vehicles"
    
    id = Column(Integer,primary_key=True,index=True)
    model = Column(String)
    year = Column(Integer)
    color = Column(String)
    available = Column(Boolean,default=True,nullable=False)
    active = Column(Boolean,default=True,nullable=False)
    plate_number = Column(String,unique=True)
    