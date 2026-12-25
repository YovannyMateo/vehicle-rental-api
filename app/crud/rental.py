from fastapi import HTTPException
from sqlalchemy.orm import Session
from app.schemas.rental import RentalCreate,RentalUpdate,RentalPatch,RentalStatus
from app.models.rental import Rental
from app.models.user import User
from app.models.vehicle import Vehicle
from datetime import datetime,timedelta
from enum import Enum


def create_rental(db: Session, renta: RentalCreate, user: User ):
    
    
    vehicle = db.query(Vehicle).filter(Vehicle.id == renta.vehicle_id).first()
    
    if not vehicle:
        raise HTTPException(status_code=404,detail="vehicle not found")
    
    if not vehicle.available == True or not vehicle.active == True:
        raise HTTPException(status_code=400,detail="vehicle not available for the moment")
           
            
    rental_create = Rental(**{**renta.model_dump(),"user_id": user.id})
    
    if rental_create.start_date >= rental_create.end_date:
        raise HTTPException(status_code=400,detail="the start date must be before the end date.")
    
    if rental_create.end_date - rental_create.start_date < timedelta(hours=72):
        raise HTTPException(status_code=400,detail="rent requiare a minimum of 72 hours")
        
    
    if db.query(Rental).filter(Rental.vehicle_id == renta.vehicle_id, Rental.start_date < renta.end_date,Rental.end_date > renta.start_date).first():
        raise HTTPException(status_code=400,detail="vehicle not available for the moment")
        
    
    db.add(rental_create)
    db.commit()
    db.refresh(rental_create)
    
    return rental_create



def rental_list(db: Session, user: User, status: RentalStatus = RentalStatus.all):

    now = datetime.now()

    if user.role == "admin":
        rentals = db.query(Rental)
    else:
        rentals = db.query(Rental).filter(Rental.user_id == user.id)

    if status == RentalStatus.current:
        rentals = rentals.filter(
            Rental.start_date <= now,
            Rental.end_date > now
        )

    elif status == RentalStatus.upcoming:
        rentals = rentals.filter(
            Rental.start_date > now
        )

    elif status == RentalStatus.history:
        rentals = rentals.filter(
            Rental.end_date <= now
        )

   
    return rentals.all()



def find_rental_by_id(db: Session, id: int, user: User):
    
    if user.role == "admin":
       rental = db.query(Rental).filter(Rental.id == id).first()
       if not rental:
            raise HTTPException(status_code=404,detail="renta not found")             
       
    else:
        rental = db.query(Rental).filter(Rental.id == id,Rental.user_id == user.id).first()
        if not rental:
                raise HTTPException(status_code=404,detail="renta not found")
        
    return rental




def update_rental(db: Session, id: int, renta: RentalUpdate, user: User):
    
    
    
    if renta.start_date >= renta.end_date:
        raise HTTPException(status_code=400,detail="the start date must be before the end date.")
    
    
    if renta.end_date - renta.start_date < timedelta(hours=72):
        raise HTTPException(status_code=400,detail="rent requiare a minimum of 72 hours")
 
                
    if user.role =="admin":
       rental_update = db.query(Rental).filter(Rental.id == id).first()
       if not rental_update:
                raise HTTPException(status_code=404,detail="renta not found")

    
    else:
        rental_update = db.query(Rental).filter(Rental.id == id,Rental.user_id == user.id).first()
        if not rental_update:
            raise HTTPException(status_code=404,detail="renta not found")
        
    
    vehicle = db.query(Vehicle).filter(Vehicle.id == rental_update.vehicle_id).first()

    if not vehicle.active or not vehicle.available:
        raise HTTPException(status_code=400,detail="vehicle inactive or unavailable")
        
   
    
    
    
    if db.query(Rental).filter(Rental.vehicle_id == rental_update.vehicle_id, Rental.start_date < renta.end_date,Rental.end_date > renta.start_date,Rental.id != id).first():
            raise HTTPException(status_code=400,detail="rental date conflict")
        
    rental_update.start_date = renta.start_date
    rental_update.end_date = renta.end_date

    
    db.commit()
    db.refresh(rental_update)
    
    
    return rental_update


def update_rental_patch(db: Session, id: int, renta: RentalPatch, user: User):
    
  
    
    if user.role =="admin":
       rental_patch = db.query(Rental).filter(Rental.id == id).first()
       if not rental_patch:
                raise HTTPException(status_code=404,detail="renta not found")
    else:
        rental_patch = db.query(Rental).filter(Rental.id == id,Rental.user_id == user.id).first()
    
        if not rental_patch:
            raise HTTPException(status_code=404,detail="renta not found")
        
        
    vehicle = db.query(Vehicle).filter(Vehicle.id == rental_patch.vehicle_id).first()
    
    if not vehicle.active or not vehicle.available:
        raise HTTPException(status_code=400,detail="vehicle inactive or unavailable")
    
    rental_unset =  renta.model_dump(exclude_unset=True)
    
    
    new_start_date = renta.start_date if renta.start_date is not None else rental_patch.start_date
    new_end_date = renta.end_date if renta.end_date is not None else rental_patch.end_date
    
    
    if new_start_date >= new_end_date:
        raise HTTPException(
        status_code=400,
        detail="the start date must be before the end date."
    )
        
    if new_end_date - new_start_date < timedelta(hours=72):
            raise HTTPException(status_code=400,detail="rent requiare a minimum of 72 hours")
        
            
    if db.query(Rental).filter(Rental.vehicle_id == rental_patch.vehicle_id, Rental.start_date < new_end_date,Rental.end_date > new_start_date,Rental.id != id).first():
        raise HTTPException(status_code=400,detail="rental date conflict")   
            
    
    for key, value in rental_unset.items():
        setattr(rental_patch, key, value)
        
   
         
    db.commit()
    db.refresh(rental_patch)
         
    return rental_patch
        
    
def delete_rental(db: Session, id: int, user: User):

    if user.role == "admin": 
        rental_delete = db.query(Rental).filter(Rental.id == id).first()
        if not rental_delete:
            raise HTTPException(status_code=404,detail="renta not found")
    else:
        rental_delete = db.query(Rental).filter(Rental.id == id,Rental.user_id == user.id).first()
        if not rental_delete:
                    raise HTTPException(status_code=404,detail="renta not found")

        now = datetime.now()
    
        if rental_delete.end_date <= now:
            raise HTTPException(status_code=403,detail="cannot delete historycal rents")
    
        if rental_delete.start_date <= now and rental_delete.end_date > now:
           raise HTTPException(status_code=403,detail="cannot delete currrent rents")
    


    db.delete(rental_delete)
    db.commit()

    return rental_delete



        
        
    
    