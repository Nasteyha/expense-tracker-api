from fastapi import FastAPI, Depends
from sqlalchemy.orm import Session
from pydantic import BaseModel
from database import Base, engine, SessionLocal, Expense

app = FastAPI()

Base.metadata.create_all(bind=engine)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# This defines the shape of data we expect when adding an expense
class ExpenseInput(BaseModel):
    amount: float
    category: str
    description: str
    date: str

@app.get("/")
def home():
    return {"message": "Expense Tracker is running!"}

@app.post("/expenses")
def add_expense(expense: ExpenseInput, db: Session = Depends(get_db)):
    new_expense = Expense(
        amount=expense.amount,
        category=expense.category,
        description=expense.description,
        date=expense.date
    )
    db.add(new_expense)
    db.commit()
    db.refresh(new_expense)
    return new_expense

@app.get("/expenses")
def get_expenses(db: Session = Depends(get_db)):
    expenses = db.query(Expense).all()
    return expenses

@app.get("/expenses/summary")
def get_summary(db: Session = Depends(get_db)):
    expenses = db.query(Expense).all()
    summary = {}
    for expense in expenses:
        category = expense.category
        if category not in summary:
            summary[category] = 0
        summary[category] += expense.amount
    return summary

@app.get("/expenses/filter")
def filter_expenses(category: str, db: Session = Depends(get_db)):
    expenses = db.query(Expense).filter(Expense.category == category).all()
    return expenses

@app.delete("/expenses/{id}")
def delete_expense(id: int, db: Session = Depends(get_db)):
    expense = db.query(Expense).filter(Expense.id == id).first()
    db.delete(expense)
    db.commit()
    return {"message": f"Expense {id} deleted"}

@app.put("/expenses/{id}")
def update_expense(id: int, expense: ExpenseInput, db: Session = Depends(get_db)):
    existing = db.query(Expense).filter(Expense.id == id).first()
    existing.amount = expense.amount
    existing.category = expense.category
    existing.description = expense.description
    existing.date = expense.date
    db.commit()
    db.refresh(existing)
    return existing

@app.get("/expenses/filter-by-date")
def filter_expenses(date: str, db: Session = Depends(get_db)):
    expenses= db.query(Expense).filter(Expense.date == date).all()
    return expenses