
from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel, Field, field_validator, model_validator # field validator lets you add custom rules (like "must be 6 digits" or "must look like an email") beyond just the basic type (str, int, float)
import re
from typing import Literal
from datetime import date
import mysql.connector
from database import get_connection
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI() # creates application

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://192.168.1.244:8000", "http://localhost:5173", "http://160.187.81.167:8082","http://www.aryanraj.co.in","https://www.aryanraj.co.in"],
    allow_methods=["*"],
    allow_headers=["*"],
)



class Empl(BaseModel): # pydantic model, it describes what json is allowed in. If someone sends bad 
                      # data, FastAPI rejects it automatically with a 422 error. This replaces much of what Employee.__init__ did by hand.
    employee_code: str = Field(max_length=20)
    first_name: str = Field(max_length=100)
    last_name:str = Field(max_length=100) 
    email:str
    phone: str
    date_of_birth: date
    gender: str | None = None
    designation: str
    date_of_joining: date
    employment_type: Literal["Full-time","Part-time","Contract","Intern"]
    employment_status: Literal["Active","Inactive","On Leave"]
    salary: float = Field(ge=0) # ge = "greater than or equal to"
    address: str | None = None # The default value, meaning if no value is provided for address, it automatically defaults to None,, indicating that address can hold either a string (str) or None.


    @field_validator("phone") 
    @classmethod
    def validate_phone(cls, value):
        if not re.fullmatch(r"\d{10}",value):
            raise ValueError("Invalid phone number. Please enter a 10-digit number.")
        return value

    @field_validator("email")
    @classmethod 
    def validate_email(cls,value):
        value=value.lower()
        if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", value):  # Basic email validation pattern
            raise ValueError("Invalid email address. Please enter a valid email.")
        return value

    @field_validator("first_name","last_name","email","designation","phone","employee_code", mode="before")       
    @classmethod
    def clean_text(cls,value):
        if isinstance(value,str): 
            value=value.strip()
            if not value:
                raise ValueError("Field cannot be empty.")
        return value

    @field_validator("gender", "address", mode="before")
    @classmethod
    def clean_optional_text(cls, value):
        if isinstance(value, str):
            value = value.strip()
            return value or None  # turns "   " into None instead of saving blanks
        return value

    @field_validator("date_of_birth")
    @classmethod
    def check_born_on(cls, value):
        today = date.today()
        if value > today:
            raise ValueError("Date of birth cannot be in the future")
        age = today.year - value.year - ((today.month, today.day) < (value.month, value.day))
        if age < 16:
            raise ValueError("Must be at least 16 years old")
        if age > 100:
            raise ValueError("Date of birth is not realistic")
        return value

# A rule that uses two fields can't live in a field_validator. Use a model_validator, which runs after all fields are checked.
# from pydantic import model_validator

# class LoanIn(BaseModel):
#     borrowed_on: date
#     due_on: date

#     @model_validator(mode="after")
#     def check_dates(self):
#         if self.due_on <= self.borrowed_on:
#             raise ValueError("Due date must be after borrowed date")
#         return self
    @model_validator(mode="after")
    def check_joining_date(self):
        if self.date_of_joining <= self.date_of_birth:
            raise ValueError("Date of joining cannot be before or on date of birth")
        return self


@app.post("/employees", status_code=201)
def create_emp(emp:Empl):  
    conn=get_connection() # get_connection() opens the line to MySQL, and cursor sends SQL.
    cursor=conn.cursor(dictionary=True)
    try:
        cursor.execute("select id from employees where employee_code=%s or email=%s",(emp.employee_code,emp.email)) 
      
        if cursor.fetchone():
            raise HTTPException(status_code=400, detail="Employee code/E-Mail already exists.")
        
        cursor.execute("Insert into employees (employee_code,first_name,last_name,email,phone,date_of_birth,gender,designation,date_of_joining,employment_type,employment_status,salary,address) " \
        "values (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)", 
        (emp.employee_code,emp.first_name,emp.last_name,emp.email,emp.phone,emp.date_of_birth,emp.gender,emp.designation,emp.date_of_joining,emp.employment_type,emp.employment_status,emp.salary,emp.address))
        
        conn.commit()


        cursor.execute("Select * from employees where id=%s",(cursor.lastrowid,)) # The comma after cursor.lastrowid is deliberate. A tuple with one item needs that trailing comma.
        return cursor.fetchone()
       
    except mysql.connector.Error:
        conn.rollback()
        raise HTTPException(status_code=500,detail="Database exception")
    finally:
        cursor.close()
        conn.close()


@app.get("/employees/{id}")
def get_employees_by_ID(id:int):
    conn=get_connection()
    cursor=conn.cursor(dictionary=True)
    try:
        cursor.execute("select * from employees where id=%s",(id,))
        employ= cursor.fetchone()
        if employ is None:
            raise HTTPException(status_code=404,detail="Employee not found")
        return employ
    except mysql.connector.Error:
        raise HTTPException(status_code=500, detail="Database error")
    finally:
        cursor.close()
        conn.close()





@app.get("/employees")
def get_employees(
    status:str | None=None, 
    search: str | None=None,
    page:int = Query(1,ge=1),
    limit: int= Query(10,ge=1,le=100)):
 
    conn=get_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        where=" WHERE 1=1"
        params=[]
        
        if search:
            where+=" and (employee_code like %s or first_name like %s or last_name like %s or email like %s)"
            params+=[f"%{search}%"]*4

        if status:
            where+=" and employment_status=%s"
            params.append(status)

        cursor.execute("select count(*) as total from employees"+ where,params)
        total=cursor.fetchone()["total"]


        offset=(page-1)*limit
        cursor.execute(
            "select * from employees "+where+" order by id limit %s offset %s", params + [limit,offset], 
        )

        return {
            "total": total,
            "page": page,
            "limit":limit,
            "data": cursor.fetchall(), 
                }


    except mysql.connector.Error:
        raise HTTPException(status_code=500, detail="Database error")
    finally:
        cursor.close()
        conn.close()



@app.put("/employees/{id}")
def update_employee(id:int, emp:Empl):
    conn=get_connection()
    cursor=conn.cursor(dictionary=True)
    try:
        cursor.execute("select id from employees where id=%s", (id,))
        if cursor.fetchone() is None:
            raise HTTPException(status_code=404, detail="Employee not found")

        cursor.execute(
    "select id from employees where (employee_code=%s or email=%s) and id!=%s",
    (emp.employee_code, emp.email, id))
        if cursor.fetchone():
            raise HTTPException(status_code=400, detail="Employee Code / E-Mail already exists.")
        
        cursor.execute(
    "update employees set employee_code=%s, first_name=%s, last_name=%s, email=%s, "
    "phone=%s, date_of_birth=%s, gender=%s, designation=%s, date_of_joining=%s, "
    "employment_type=%s, employment_status=%s, salary=%s, address=%s where id=%s",
    (emp.employee_code, emp.first_name, emp.last_name, emp.email,
     emp.phone, emp.date_of_birth, emp.gender, emp.designation, emp.date_of_joining,
     emp.employment_type, emp.employment_status, emp.salary, emp.address, id))
        # Check for duplicates, ignoring itself. AND id != %s means "other books only". This is your old skip_id idea, now in SQL. Without it, saving a book with its own unchanged ISBN would be rejected as a duplicate


        conn.commit()
        cursor.execute("select * from employees where id=%s",(id,))
        return cursor.fetchone()
        
        
    except mysql.connector.Error:
        conn.rollback()
        raise HTTPException(status_code=500, detail="Database error")
    finally:
        cursor.close()
        conn.close()


        
@app.delete("/employees/{id}", status_code=204)
def delete_employee(id:int):
    conn=get_connection()
    cursor=conn.cursor(dictionary=True)
    try:
        cursor.execute("Select id from employees where id=%s",(id,))
        if cursor.fetchone() is None:
            raise HTTPException(status_code=404,detail="Employee Not Found.")

        cursor.execute("Delete from employees where id=%s",(id,))
        conn.commit()
    except mysql.connector.Error:
        conn.rollback()
        raise HTTPException(status_code=500, detail="Database Error")
    finally:
        cursor.close()
        conn.close()