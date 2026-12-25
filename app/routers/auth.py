from fastapi import APIRouter, Depends
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session

from app.schemas.user import UserCreate,UserLogin,UserResponse,TokenAccess
from app.crud.user import create_user,login_user
from app.database import get_db



router = APIRouter()

@router.post("/register",response_model=UserResponse)
def register(user: UserCreate, db: Session = Depends(get_db)):
    return create_user(db, user)
    
    
@router.post("/login",response_model=TokenAccess)
def login( db: Session = Depends(get_db), data: OAuth2PasswordRequestForm = Depends()):
    
    user = UserLogin(username=data.username, password=data.password)
    
    return login_user(db,user)
    
    
    
