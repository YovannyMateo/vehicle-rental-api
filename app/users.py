from fastapi import APIRouter,Depends
from app.auth import get_current_user,requiere_admin 
from app.models.user import User
from app.schemas.user import UserResponse


router = APIRouter()


@router.get("/me",response_model=UserResponse)
def get_me(current_user: User = Depends(get_current_user)):
    return current_user

@router.get("/admin")
def admin(user: User = Depends(requiere_admin)):
    return(f"welcome admin{user.username}")
    
   
