from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.models.user import User
from app.schemas.user import UserCreate,UserLogin
from app.auth import hash_password,verify_password,create_access_token
from app.database import get_db
from app.models.user import User



def create_user(db: Session, user: UserCreate):
    
    usuario_existente = db.query(User).filter(
        User.username == user.username
        ).first()
    
    if usuario_existente:
        raise HTTPException(status_code=400, detail="username already exists")
        
    
    usuario = User(
       username = user.username,
       password = hash_password(user.password),
       role="customer"
   )

    db.add(usuario)
    db.commit()
    db.refresh(usuario)
   
   
    return usuario

    



def login_user(db: Session, user: UserLogin):
    
    usuario_existente = db.query(User).filter(
        User.username == user.username
        ).first()
    
    if  not usuario_existente:
        raise HTTPException(status_code=401,detail="invalid username or password")
    
    password_correcta = verify_password(user.password, usuario_existente.password)
    
    if  not password_correcta:
        raise HTTPException(status_code=401,detail="invalid username or password")
    
    payload = {
        "sub": usuario_existente.username,
        "role": usuario_existente.role
        
    }
    
    access_token = create_access_token(payload)
    
    return {
        "access_token": access_token,
        "token_type" : "bearer"
        
    }
    
   
    
    
    
    


