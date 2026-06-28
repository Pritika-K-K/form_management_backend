from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from database import engine, Base
from routers import users, forms

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Form Management System")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000","https://eeccampuslife.com"],
    
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(users.router)
app.include_router(forms.router)

@app.get("/")
def root():
    return {"message": "Form Management System API is running"}