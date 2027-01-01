from fastapi import FastAPI
from app.routers import auth,vehicle,rental


from app.models.user import User
from app.models.vehicle import Vehicle

app = FastAPI()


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
    
    
    
    