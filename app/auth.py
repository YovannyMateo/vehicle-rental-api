from fastapi import HTTPException,Depends
import bcrypt
from datetime import datetime,timedelta,timezone
from  jose import jwt
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.user import User
import os
from dotenv import load_dotenv


oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/login")

load_dotenv()

SECRET_KEY = os.getenv("SECRET_KEY")

if not SECRET_KEY:
    raise RuntimeError(
        "SECRET_KEY no está configurada"
    )

ALGORITHM = "HS256"



def hash_password(password: str):
    password = password.encode("utf-8")
    hashed_password = bcrypt.hashpw(password,bcrypt.gensalt())
    return hashed_password.decode("utf-8")

def verify_password(password: str, hashed_password: str):
    password = password.encode("utf-8")
    hashed_password = hashed_password.encode("utf-8")
    return bcrypt.checkpw(password,hashed_password)
    
    
def create_access_token(payload: dict):
    
    payload_copia = payload.copy()
    
    payload_copia["exp"] = datetime.now(timezone.utc) + timedelta(minutes=15)
    
    return jwt.encode(payload_copia,SECRET_KEY,algorithm=ALGORITHM)

def verify_access_token(access_token: str):
    
    try:
        payload = jwt.decode(access_token,SECRET_KEY,algorithms=[ALGORITHM])
        
        return payload
        
    except Exception:
        raise HTTPException(status_code=401,detail="token invalido")
        
        
def get_current_user(access_token: str = Depends(oauth2_scheme),db: Session = Depends(get_db)):
    
    payload = verify_access_token(access_token)
    
    username = payload.get("sub")
    
    usuario = db.query(User).filter(User.username == username).first()
    
    if not usuario:
        raise HTTPException(status_code=401,detail="token invalido")
    
    return usuario
    
    

def requiere_admin(current_user: User = Depends(get_current_user)):
    
    if  current_user.role != "admin":
        raise HTTPException(status_code=403,detail="requiere admin role")
    return current_user 
    
        
        
        


    
    