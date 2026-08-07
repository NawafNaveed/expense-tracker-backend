from fastapi import FastAPI
from app.routes import ( auth,profile, finance, expense,dashboard, income_history)
from fastapi.middleware.cors import CORSMiddleware 

app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000","https://expense-tracker-nawaf-naveed.vercel.app", "https://expense-tracker-delta-five-84.vercel.app"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.include_router(finance.router)
app.include_router(income_history.router)
app.include_router(auth.router)
app.include_router(profile.router)
app.include_router(expense.router)
app.include_router(dashboard.router)
@app.get("/")
def root():
    return {"message": "Expense Tracker Backend Running"}