from fastapi import HTTPException,Depends
from sqlalchemy.orm import Session
from app.models.vehicle import Vehicle
from app.schemas.vehicle import VehicleCreate,VehicleUpdate,VehiclePatch,VehicleStatus
from app.models.user import User

def create_vehicle(db: Session, vehicle: VehicleCreate):
    
    vehiculo = Vehicle(**vehicle.model_dump())
    
    db.add(vehiculo)
    db.commit() 
    db.refresh(vehiculo)
    
    
    return vehiculo
    
    
def list_vehicles(db: Session, user: User, status: VehicleStatus = VehicleStatus.all):
    
    if user.role != "admin":
        vehicles = db.query(Vehicle).filter(Vehicle.active == True).all()
    else:
        if status == VehicleStatus.active:
            vehicles = db.query(Vehicle).filter(Vehicle.active == True).all()
        elif status == VehicleStatus.inactive:
            vehicles = db.query(Vehicle).filter(Vehicle.active == False).all()
        else:
            vehicles = db.query(Vehicle).all()
            
        
    
    return vehicles

def find_vehicle_by_id(db: Session, id: int, user: User):
    
    if  user.role != "admin":
        vehicle = db.query(Vehicle).filter(Vehicle.id == id,Vehicle.active == True).first()         
        
    else:
        vehicle = db.query(Vehicle).filter(Vehicle.id == id).first() 
       
    if not vehicle:
        raise HTTPException(status_code=404,detail="vehicle not found")
    

    return vehicle


def update_vehicle_only_admin(db: Session, id: int, vehicle: VehicleUpdate):
    
    vehicle_update = db.query(Vehicle).filter(Vehicle.id == id).first()
    
    if not vehicle_update:
        raise HTTPException(status_code=404,detail="vehicle not found")
    
    vehicle_update.model = vehicle.model
    vehicle_update.color = vehicle.color
    vehicle_update.year = vehicle.year
    vehicle_update.available = vehicle.available
    
    db.commit()
    db.refresh(vehicle_update)
    
    return vehicle_update


def delete_vehicle_only_admin(db: Session, id: int):
    
    vehicle_delete = db.query(Vehicle).filter(Vehicle.id == id).first()
    
    if not vehicle_delete:
        raise HTTPException(status_code=404,detail="vehicle not found")
    
    
    vehicle_delete.active = False
  
    
    db.commit()
    
    
    return vehicle_delete

def update_vehicle_patch(db: Session, id: int, vehicle: VehiclePatch):    
    
    
    vehicle_patch = db.query(Vehicle).filter(Vehicle.id == id).first()
    
    if not vehicle_patch:
         raise HTTPException(status_code=404,detail="vehicle not found")
        
        
    vehicle_unset = vehicle.model_dump(exclude_unset=True)
  
    
    for key, value in vehicle_unset.items():
        
        setattr(vehicle_patch, key,value)
        
        
    db.commit()
    db.refresh(vehicle_patch)
    
    
    return vehicle_patch
    
def reactivate_vehicle(db: Session, id: int):
    
    vehicle_reactivate = db.query(Vehicle).filter(Vehicle.id == id).first()
    
    if not vehicle_reactivate:
        raise HTTPException(status_code=404, detail="vehicle not found")
    
    vehicle_reactivate.active = True
    
    db.commit()
    db.refresh(vehicle_reactivate)
    
    
    return vehicle_reactivate
    

  
