from sqlalchemy import Column,Integer,ForeignKey,DateTime
from sqlalchemy.orm import relationship
from app.database import Base
from app.models.user import User
from app.models.vehicle import Vehicle


class Rental(Base):
    
    __tablename__ ="rentals"
    
    id = Column(Integer,primary_key=True,index=True)
    user_id = Column(Integer,ForeignKey("users.id"),nullable=False)
    vehicle_id = Column(Integer,ForeignKey("vehicles.id"),nullable=False)
    
    user = relationship(User)
    vehicle = relationship(Vehicle)
    
    start_date = Column(DateTime,nullable=False)
    end_date = Column(DateTime,nullable=False)