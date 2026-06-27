from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from database import engine, Base
from routers import users, forms, responses

# Create all tables on startup
Base.metadata.create_all(bind=engine)

app = FastAPI(title="Form Management System")

# Allow React frontend to connect (update origin when deploying)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register routers
app.include_router(users.router)
app.include_router(forms.router)
app.include_router(responses.router)

@app.get("/")
def root():
    return {"message": "Form Management System API is running"}