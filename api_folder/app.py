# step-1: Inorder to connect with fastapi we need to Configure database connection

# from api_folder.fast_db import DATABASE_URL
from sqlalchemy import create_engine 
from sqlalchemy.orm import sessionmaker,declarative_base 

# postgresql://postgres:password@hostname:5433(port)/databasename
DATABASE_URL = "postgresql://postgres:Nazar123@localhost:5433/student_db" 



engine = create_engine(DATABASE_URL)

SessionLocal = sessionmaker(
    autocommit=False,  
    autoflush=False, # write the sql query
    bind=engine
)

Base = declarative_base() 

# step-2: create the database model 

from sqlalchemy import Column, Integer,String 

class Student(Base):
    __tablename__ = "students"

    id = Column(Integer,primary_key=True,index=True) 
    name = Column(String(100),nullable=False) 
    age = Column(Integer)
    email = Column(String(150)) 

# step-3: Create Pydantic Schemas

from pydantic import BaseModel, ConfigDict 

class StudentCreate(BaseModel):
    name: str
    age: int
    email: str

class StudentUpdate(BaseModel):
    name: str | None = None
    age: int | None = None
    email: str | None = None 

# class StudentResponse(BaseModel):
#     id: int
#     age: str | None
#     email: str | None

class StudentResponse(BaseModel):
    id: int
    name: str
    age: int | None = None
    email: str | None = None

    model_config = ConfigDict(from_attributes=True)  

# step-4: Create database session dependency

from sqlalchemy.orm import Session 

def get_db():
    db = SessionLocal() 
    try:
        yield db
    finally:
        db.close() 

# let's build CRUD operations using postgresql

import os
import json
from fastapi import FastAPI, Depends, HTTPException, status, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse

app = FastAPI(title="Student Management API with A2UI") 

# Enable CORS for React frontend (Vite runs on 5173 by default)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
) 

# ------------------------------------------------------------------------------
# 1. GET /students - Read all students
# ------------------------------------------------------------------------------
@app.get("/students", response_model=list[StudentResponse])
def get_students(db: Session = Depends(get_db)):
    """
    Retrieve all student records from PostgreSQL.
    Replaces: 'return students'
    """
    students = db.query(Student).all()
    return students


# ------------------------------------------------------------------------------
# 2. GET /students/{id} - Read a single student by ID
# ------------------------------------------------------------------------------
@app.get("/students/{id}", response_model=StudentResponse)
def get_student_by_id(id: int, db: Session = Depends(get_db)):
    """
    Retrieve a specific student by primary key ID.
    """
    student = db.query(Student).filter(Student.id == id).first()
    if not student:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, 
            detail="Student not found"
        )
    return student

# ------------------------------------------------------------------------------
# 3. POST /students - Create a new student
# ------------------------------------------------------------------------------
@app.post("/students", status_code=status.HTTP_201_CREATED)
def create_student(student: StudentCreate, db: Session = Depends(get_db)):
    """
    Insert a new student into PostgreSQL.
    - db.add(): Stages the new object in session
    - db.commit(): Permanently saves the record into the database
    - db.refresh(): Reloads the object with DB-generated attributes (like ID)
    Replaces: 'students.append(student)'
    """
    new_student = Student(
        name=student.name,
        age=student.age,
        email=student.email
    )
    db.add(new_student)
    db.commit()
    db.refresh(new_student)
    return {
        "message": "Student added successfully",
        "data": StudentResponse.model_validate(new_student)
    }


# ------------------------------------------------------------------------------
# 4. PUT /students/{id} - Update complete student details
# ------------------------------------------------------------------------------
@app.put("/students/{id}")
def update_student(id: int, student: StudentCreate, db: Session = Depends(get_db)):
    """
    Completely replace / update an existing student record.
    """
    existing_student = db.query(Student).filter(Student.id == id).first()
    if not existing_student:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, 
            detail="Student not found"
        )

    # Overwrite all fields
    existing_student.name = student.name
    existing_student.age = student.age
    existing_student.email = student.email

    db.commit()
    db.refresh(existing_student)
    return {
        "message": "Student updated successfully",
        "data": StudentResponse.model_validate(existing_student)
    }


# ------------------------------------------------------------------------------
# 5. PATCH /students/{id} - Partially update selected student fields
# ------------------------------------------------------------------------------
@app.patch("/students/{id}")
def patch_student(id: int, student: StudentUpdate, db: Session = Depends(get_db)):
    """
    Update only the fields provided in the request body.
    Replaces: 's.update(data)'
    """
    existing_student = db.query(Student).filter(Student.id == id).first()
    if not existing_student:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, 
            detail="Student not found"
        )

    # Extract only fields that were explicitly provided by the client
    update_data = student.model_dump(exclude_unset=True)
    if not update_data:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, 
            detail="No fields provided for update"
        )

    for key, value in update_data.items():
        setattr(existing_student, key, value)

    db.commit()
    db.refresh(existing_student)
    return {
        "message": "Student partially updated",
        "data": StudentResponse.model_validate(existing_student)
    }


# ------------------------------------------------------------------------------
# 6. DELETE /students/{id} - Remove student from database
# ------------------------------------------------------------------------------
@app.delete("/students/{id}")
def delete_student(id: int, db: Session = Depends(get_db)):
    """
    Delete a student record permanently from PostgreSQL.
    Replaces: 'students.remove(s)'
    """
    existing_student = db.query(Student).filter(Student.id == id).first()
    if not existing_student:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, 
            detail="Student not found"
        )

    db.delete(existing_student)
    db.commit()
    return {"message": "Student deleted successfully"}
