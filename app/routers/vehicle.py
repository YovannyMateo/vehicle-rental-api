from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas.vehicle import VehicleCreate,VehicleResponse,VehicleUpdate,VehiclePatch,VehicleStatus
from app.crud.vehicle import create_vehicle,list_vehicles,find_vehicle_by_id,update_vehicle_only_admin,delete_vehicle_only_admin,update_vehicle_patch,reactivate_vehicle
from app.auth import requiere_admin,get_current_user
from app.models.user import User
from typing import List
router = APIRouter()

@router.post("/create_vehicle",response_model=VehicleResponse)
def new_vehicle(vehicle: VehicleCreate, db: Session = Depends(get_db), user: User = Depends(requiere_admin)):
    
    return create_vehicle(db,vehicle)
    
 
@router.get("/vehicles",response_model=List[VehicleResponse]) 
def vehicles_list(db: Session = Depends(get_db),status: VehicleStatus = VehicleStatus.all ,user: User = Depends(get_current_user)):
    
    vehicles = list_vehicles(db,user,status)
    
    return vehicles
    
@router.get("/vehicles/{id}", response_model=VehicleResponse)
def find_vehicle(id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    
    vehicle = find_vehicle_by_id(db,id,user)
    
    return vehicle
    
@router.put("/vehicles/{id}", response_model=VehicleResponse)
def update_vehicle_admin( vehicle: VehicleUpdate, id: int, db: Session = Depends(get_db), user: User= Depends(requiere_admin)):
    
    vehicle_update = update_vehicle_only_admin(db,id,vehicle)
    
    return vehicle_update


@router.delete("/vehicles/{id}",response_model=VehicleResponse)
def delete_vehicle(id: int, db: Session = Depends(get_db), user: User = Depends(requiere_admin)):
    
    vehicle_delete = delete_vehicle_only_admin(db,id)
    
    return vehicle_delete

@router.patch("/vehicles/{id}",response_model=VehicleResponse)

def vehicle_patch(id: int, vehicle: VehiclePatch, db: Session = Depends(get_db), user: User = Depends(requiere_admin)):
    
    
    vehicles_patch = update_vehicle_patch(db,id,vehicle)
    
    return vehicles_patch

@router.post("/vehicles/{id}",response_model=VehicleResponse)
def vehicle_reactivate(id: int, db: Session = Depends(get_db), user: User = Depends(requiere_admin)):
    
    vehicle_reactivate = reactivate_vehicle(db,id)
    
    
    return vehicle_reactivate
    
    