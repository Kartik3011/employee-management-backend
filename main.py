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
from pydantic import BaseModel, field_validator # field validator lets you add custom rules (like "must be 6 digits" or "must look like an email") beyond just the basic type (str, int, float)
import re

app = FastAPI() # creates application

employees={}

class Empl(BaseModel): # pydantic model, it describes what json is allowed in. If someone sends bad 
                      # data, FastAPI rejects it automatically with a 422 error. This replaces much of what Employee.__init__ did by hand.
    id : int
    employee_code: str
    first_name: str
    last_name:str 
    email:str
    phone: str
    salary: float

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
        if not re.fullmatch(r"[^@]+@[^@]+\.[^@]+", value):  # Basic email validation pattern
            raise ValueError("\nInvalid email address. Please enter a valid email.")
        return value

# check_email(Empl, "asha@example.com")
# #            │            │
# #            ▼            ▼
# def check_email(cls,    value):

# Each slot catches something sent by a different helper:

# cls (slot 1) catches which class is running the check (Empl). Python drops this into the first slot automatically because of @classmethod.

# value (slot 2) catches the actual text or number from the JSON ("asha@example.com"). Pydantic drops this into the second slot because of @field_validator("email").

@app.post("/employees", status_code=201)
def create_emp(emp:Empl):  # emp is the parameter name holding an instance of your Empl Pydantic model, built automatically from the incoming JSON request body.
    for existing in employees.values():
        if existing.id==emp.id:
            raise HTTPException(status_code=400, detail="Employee ID already exists. Please enter a unique ID.")
        if existing.employee_code.lower()==emp.employee_code.lower():
            raise HTTPException(status_code=400, detail="Employee Identification Code already exists. Please enter a unique code.")
        if existing.email.lower()==emp.email.lower():
            raise HTTPException(status_code=400, detail="Employee E-Mail already exists.")
    employees[emp.id]=emp

    return emp

# Empl-	the blueprint (the class)	
# emp-	the new employee that just arrived	
# employees- 	the dictionary holding all saved employees	
# existing-	one saved employee, picked during the loop
# inside create_emp, emp behaves like a regular Python object with those fields as attributes (emp.emp_id is "E101", emp.emp_salary is 75000.0, and so on). When you return emp, FastAPI automatically converts that Empl object back into JSON for the response

@app.get("/employees")
def get_all_emp():
    return list(employees.values())

@app.get("/employees/{id}")
def get_emp_by_id(id:int):
    if id not in employees:
        raise HTTPException(status_code=404,detail="Employee ID not found.")
    return employees[id]