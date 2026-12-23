# It does feel like doing the same work three times, but the assignment is built that way on purpose. Each day you meet the same problem in a new tool.

# What gets thrown away

# The menu, input() and print() are only for typing at a terminal. An API has no keyboard, so frontend React app sends JSON instead.
# Employee.__init__ with its raise ValueError checks is replaced by the Pydantic model and its validators.
# The employees dictionary is replaced by MySQL on Day 4.

# What carries over

# The regex patterns: \d{10} for phones and your email pattern are exactly the same.
# The rules: name required, salary not negative, unique code, unique email.
# The CRUD shape: add, get all, get one, update and delete are the same five operations, now behind URLs.
# The duplicate-check idea, looping and comparing existing with the new record.
# The habit of using error messages and status codes in place of crashes.

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field, field_validator # field validator lets you add custom rules (like "must be 6 digits" or "must look like an email") beyond just the basic type (str, int, float)
import re
from typing import Literal
from datetime import date
import mysql.connector
from database import get_connection

app = FastAPI() # creates application

employees={}

class Empl(BaseModel): # pydantic model, it describes what json is allowed in. If someone sends bad 
                      # data, FastAPI rejects it automatically with a 422 error. This replaces much of what Employee.__init__ did by hand.
    employee_code: str
    first_name: str
    last_name:str 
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

    @field_validator("email")  # these 2 are called decorators , Every validator needs its own two decorators directly above it, plus cls and value as arguments, plus return value at the end.

    @classmethod # A normal method inside a Python class receives self (an already-built object). A @classmethod receives cls (the class blueprint itself, like AddressIn or Empl) because the object doesn't exist yet.
    # Think about the timeline when a request arrives: Raw JSON arrives: {"city": "Delhi", "pincode": "11009"}.               Pydantic runs check_pincode(AddressIn, "11009") before building the AddressIn object.
    
    def validate_email(cls,value):
        value=value.lower()
        if not re.fullmatch(r"[^@]+@[^@]+\.[^@]+", value):  # Basic email validation pattern
            raise ValueError("Invalid email address. Please enter a valid email.")
        return value

    @field_validator("first_name","last_name","email","designation","phone","employee_code", mode="before")        # regex checks run on whatever text arrives. If someone sends " asha@example.com " with spaces, the regex fails before anything is stripped. For those two fields, ask Pydantic to run your function before its own checks by adding mode="before":
    @classmethod
    def clean_text(cls,value):
        if isinstance(value,str): # isinstance(value, str) asks "is this text?" -> If it is text, strip it and reject it if it's empty. -> If it isn't text, just return it. Pydantic's own type check then reports a clean 422 like "Input should be a valid string".

        #(If someone sends "first_name": 123, a number has no .strip(), so Python raises an AttributeError.)
            value=value.strip()
            if not value:
                raise ValueError("Field cannot be empty.")
        return value

# check_email(Empl, "asha@example.com")
# #            │            │
# #            ▼            ▼
# def check_email(cls,    value):

# Each slot catches something sent by a different helper:

# cls (slot 1) catches which class is running the check (Empl). Python drops this into the first slot automatically because of @classmethod.

# value (slot 2) catches the actual text or number from the JSON ("asha@example.com"). Pydantic drops this into the second slot because of @field_validator("email").

# ==============================

# DICTIONARY BASED POST METHOD

# @app.post("/employees", status_code=201)
# def create_emp(emp:Empl):              # emp is the parameter name holding an instance of your Empl Pydantic model, built automatically from the incoming JSON request body.
#     for existing in employees.values():
#         if existing.id==emp.id:
#             raise HTTPException(status_code=400, detail="Employee ID already exists. Please enter a unique ID.")
#         if existing.employee_code.lower()==emp.employee_code.lower():
#             raise HTTPException(status_code=400, detail="Employee Code already exists. Please enter a unique code.")
#         if existing.email.lower()==emp.email.lower():
#             raise HTTPException(status_code=400, detail="Employee E-Mail already exists.")

#     employees[emp.id]=emp # can we write `employees[id]=emp ` in post instead of `employees[emp.id]=emp`
#                            # No. In the POST function, id doesn't exist as your own variable. The function only receives emp, so the employee's ID lives inside it as emp.id. 

#     return emp

# =================================

# Empl-	the blueprint (the class)	
# emp-	the new employee that just arrived	
# employees- 	the dictionary holding all saved employees	
# existing-	one saved employee, picked during the loop
# inside create_emp, emp behaves like a regular Python object with those fields as attributes (emp.emp_id is "E101", emp.emp_salary is 75000.0, and so on). When you return emp, FastAPI automatically converts that Empl object back into JSON for the response

#=====================
# Delete the dictionary-based POST and write a new POST on the book pattern, with your employee fields. Check for a duplicate employee_code or email in one query: WHERE employee_code = %s OR email = %s.

@app.post("/employees", status_code=201)
def create_emp(emp:Empl):  
    conn=get_connection() # get_connection() opens the line to MySQL, and cursor sends SQL.
    cursor=conn.cursor(dictionary=True)
    try:
        cursor.execute("select id from employees where employee_code=%s or email=%s",(emp.employee_code,emp.email)) 
        # %s marks where a value goes
        # The values come in a tuple after the query, in the same order as the %s marks.
        # fetchone() returns a row if MySQL found a match, and None if it didn't.
        # if cursor.fetchone(): therefore means "a duplicate exists".
        if cursor.fetchone():
            raise HTTPException(status_code=400, detail="Employee code/E-Mail already exists.")
        
        cursor.execute("Insert into employees (employee_code,first_name,last_name,email,phone,date_of_birth,gender,designation,date_of_joining,employment_type,employment_status,salary,address) " \
        "values (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)", 
        (emp.employee_code,emp.first_name,emp.last_name,emp.email,emp.phone,emp.date_of_birth,emp.gender,emp.designation,emp.date_of_joining,emp.employment_type,emp.employment_status,emp.salary,emp.address))
        
        conn.commit()

        # The column names in the first bracket and the %s marks must be the same number, in the same order as your tuple.
        # commit() saves it. Without that line, nothing is stored.

        cursor.execute("Select * from employees where id=%s",(cursor.lastrowid,)) # The comma after cursor.lastrowid is deliberate. A tuple with one item needs that trailing comma.
        return cursor.fetchone()
        # lastrowid is the id MySQL just made. Selecting that row sends back everything, including the timestamps.
        # lastrowid is not a keyword
        # It's a built-in attribute of the cursor object, like emp.salary is an attribute of emp. The MySQL connector fills it in after every INSERT with the id MySQL just created. Python didn't create that id, so this is the only way to learn it.
    except mysql.connector.Error:
        conn.rollback()
        raise HTTPException(status_code=500,detail="Database exception")
    finally:
        cursor.close()
        conn.close()



@app.get("/employees")
def get_all_employees():
    return list(employees.values())

@app.get("/employees/{id}")
def get_employees_by_id(id:int):
    if id not in employees:
        raise HTTPException(status_code=404,detail="Employee ID not found.")
    return employees[id]

@app.put("/employees/{id}")
def update_employee(id:int, emp:Empl):
    if id not in employees:
        raise HTTPException(status_code=404,detail="Employee ID not found.")
    for key,existing in employees.items():
        if key!=id and (existing.employee_code.lower()==emp.employee_code.lower() or existing.email.lower()==emp.email.lower()):
            raise HTTPException(status_code=400,detail="Employee already exists.")
    emp.id=id      # One more thing to decide. If the URL says /employees/1 but the body has "id": 5, the record is saved under key 1 but says it's employee 5. A simple fix is to put the URL's id into the record before saving:   emp.id=id
    employees[id]=emp
    return emp

@app.delete("/employees/{id}", status_code=204)
def delete_employee(id:int):
    if id not in employees:
        raise HTTPException(status_code=404,detail="Employee ID not found.")
    del employees[id]
        