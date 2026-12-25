from pydantic import BaseModel
from typing import Optional
from enum import Enum

class VehicleCreate(BaseModel):
    
    model: str
    color: str
    year: int
    plate_number: str
    available: bool
    active: bool = True
    
    
class VehicleResponse(BaseModel):
    
    id: int
    model: str
    color: str
    year: int
    plate_number: str
    available: bool
    active: bool
    
class VehicleUpdate(BaseModel):
    
    model: str
    color: str
    year: int
    available: bool
    
    
    

class VehiclePatch(BaseModel):
    
    model: Optional[str] = None   
    color: Optional[str] = None
    year: Optional[int] = None
    available: Optional[bool] = None
    
    
    
class VehicleStatus(str, Enum):
    
    all = "all"
    active = "active"
    inactive = "inactive"
    
    
   