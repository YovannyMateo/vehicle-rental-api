from fastapi import FastAPI
from app.routers import auth,vehicle,rental


from app.database import Base, engine
from app.models.user import User
from app.models.vehicle import Vehicle

app = FastAPI()

Base.metadata.create_all(bind=engine)
app.include_router(auth.router)
app.include_router(vehicle.router)
app.include_router(rental.router)

@app.get("/")
def root():
    return {
        "name": "yovanny",
        "course": "fastapi",
        "level": "beginner"
    }
    
    
    
    