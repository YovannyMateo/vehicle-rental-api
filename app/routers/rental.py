from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session


from app.database import get_db
from app.schemas.rental import RentalPatch,RentalUpdate,RentalResponse,RentalCreate,RentalStatus
from app.crud.rental import create_rental,rental_list,update_rental,delete_rental,find_rental_by_id,update_rental_patch
from app.auth import requiere_admin,get_current_user
from app.models.user import User
from typing import List

router = APIRouter()


@router.post("/create_rental",response_model=RentalResponse)
def rental_create(renta: RentalCreate, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    
    return create_rental(db,renta,user)


@router.get("/list_rental",response_model=List[RentalResponse])
def list_rental(db: Session = Depends(get_db), user: User = Depends(get_current_user), status: RentalStatus = RentalStatus.all):
    
    return rental_list(db,user,status)


@router.get("/find_by_id/{id}",response_model=RentalResponse)
def rental_find_by_id(id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    
    return find_rental_by_id(db,id,user)


@router.put("/rental_update/{id}",response_model=RentalResponse)
def rental_update(renta: RentalUpdate, id: int, db: Session = Depends(get_db),user: User = Depends(get_current_user)):
    
    return  update_rental(db,id,renta,user)


@router.patch("/rental_patch/{id}",response_model=RentalResponse)
def rental_patch(renta: RentalPatch, id: int, db: Session = Depends(get_db),user: User = Depends(get_current_user)):
    
    return update_rental_patch(db,id,renta,user)


@router.delete("/rental_delete/{id}",response_model=RentalResponse)
def rental_delete(id: int, db: Session = Depends(get_db),user: User = Depends(get_current_user)):
    
    return delete_rental(db,id,user)
