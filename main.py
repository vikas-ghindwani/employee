from fastapi import FastAPI, HTTPException
from sqlalchemy import create_engine, Column, Integer, String, DECIMAL
from sqlalchemy.orm import declarative_base, sessionmaker
from pydantic import BaseModel
from dotenv import load_dotenv
import os

# Load .env
load_dotenv()

# TiDB Connection
DB_USER = os.getenv("TIDB_USER")
DB_PASSWORD = os.getenv("TIDB_PASSWORD")
DB_HOST = os.getenv("TIDB_HOST")
DB_PORT = os.getenv("TIDB_PORT")
DB_NAME = os.getenv("TIDB_DATABASE")

DATABASE_URL = (
    f"mysql+pymysql://{DB_USER}:{DB_PASSWORD}"
    f"@{DB_HOST}:{DB_PORT}/{DB_NAME}"
)

engine = create_engine(DATABASE_URL, echo=True)

SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)

Base = declarative_base()


# Employee Table
class EmployeeDB(Base):
    __tablename__ = "Employee"

    EmpID = Column(Integer, primary_key=True, index=True)
    EmpName = Column(String(50))
    Department = Column(String(30))
    Salary = Column(DECIMAL(10, 2))
    City = Column(String(30))


Base.metadata.create_all(bind=engine)


# Request Model
class Employee(BaseModel):
    EmpID: int
    EmpName: str
    Department: str
    Salary: float
    City: str

    class Config:
        from_attributes = True


app = FastAPI(
    title="Employee CRUD API",
    description="FastAPI + TiDB CRUD Operations",
    version="1.0"
)


# CREATE
@app.post("/employees")
def create_employee(emp: Employee):
    db = SessionLocal()

    existing = db.query(EmployeeDB).filter(
        EmployeeDB.EmpID == emp.EmpID
    ).first()

    if existing:
        db.close()
        raise HTTPException(
            status_code=400,
            detail="Employee already exists"
        )

    new_emp = EmployeeDB(
        EmpID=emp.EmpID,
        EmpName=emp.EmpName,
        Department=emp.Department,
        Salary=emp.Salary,
        City=emp.City
    )

    db.add(new_emp)
    db.commit()
    db.refresh(new_emp)
    db.close()

    return {"message": "Employee created successfully"}


# READ ALL
@app.get("/employees")
def get_all_employees():
    db = SessionLocal()

    employees = db.query(EmployeeDB).all()

    db.close()

    return employees


# READ BY ID
@app.get("/employees/{emp_id}")
def get_employee(emp_id: int):
    db = SessionLocal()

    employee = db.query(EmployeeDB).filter(
        EmployeeDB.EmpID == emp_id
    ).first()

    db.close()

    if not employee:
        raise HTTPException(
            status_code=404,
            detail="Employee not found"
        )

    return employee


# UPDATE
@app.put("/employees/{emp_id}")
def update_employee(emp_id: int, updated_emp: Employee):
    db = SessionLocal()

    employee = db.query(EmployeeDB).filter(
        EmployeeDB.EmpID == emp_id
    ).first()

    if not employee:
        db.close()
        raise HTTPException(
            status_code=404,
            detail="Employee not found"
        )

    employee.EmpName = updated_emp.EmpName
    employee.Department = updated_emp.Department
    employee.Salary = updated_emp.Salary
    employee.City = updated_emp.City

    db.commit()
    db.close()

    return {"message": "Employee updated successfully"}


# DELETE BY ID
@app.delete("/employees/{emp_id}")
def delete_employee(emp_id: int):
    db = SessionLocal()

    employee = db.query(EmployeeDB).filter(
        EmployeeDB.EmpID == emp_id
    ).first()

    if not employee:
        db.close()
        raise HTTPException(
            status_code=404,
            detail="Employee not found"
        )

    db.delete(employee)
    db.commit()
    db.close()

    return {"message": "Employee deleted successfully"}


# DELETE ALL
@app.delete("/employees")
def delete_all_employees():
    db = SessionLocal()

    count = db.query(EmployeeDB).delete()

    db.commit()
    db.close()

    return {
        "message": f"{count} employee(s) deleted"
    }