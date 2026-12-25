from pydantic import BaseModel
from datetime import datetime
from typing import Optional
from enum import Enum



class RentalCreate(BaseModel):
    
    
    vehicle_id: int
    start_date: datetime    
    end_date: datetime
    
class RentalResponse(BaseModel):
    
    id: int
    user_id: int
    vehicle_id: int
    start_date: datetime    
    end_date: datetime
    
    
class RentalUpdate(BaseModel):
    
    start_date: datetime    
    end_date: datetime
    
    
class RentalPatch(BaseModel):
    
    start_date: Optional[datetime] = None  
    end_date: Optional[datetime] = None
    

class RentalStatus(str,Enum):
    all = "all"
    current = "current"
    upcoming = "upcoming"
    history = "history"
    
        
        