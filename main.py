# uvicorn main:app --reload --host 192.168.1.244 --port 8000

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

from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel, Field, field_validator # field validator lets you add custom rules (like "must be 6 digits" or "must look like an email") beyond just the basic type (str, int, float)
import re
from typing import Literal
from datetime import date
import mysql.connector
from database import get_connection
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI() # creates application

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://192.168.1.244:8000", "http://localhost:5173"],
    allow_methods=["*"],
    allow_headers=["*"],
)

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




# @app.get("/employees/{id}")
# def get_employees_by_id(id:int):
#     if id not in employees:
#         raise HTTPException(status_code=404,detail="Employee ID not found.")
#     return employees[id]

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




# @app.get("/employees")
# def get_all_employees():
#     return list(employees.values())


# GET all is the same as GET one, with three differences:

# You want every row, so you use fetchall() instead of fetchone(). It returns a list of rows.
# There's no WHERE id = ..., because you aren't looking for one employee.
# There's no 404. An empty list is a valid answer, because "no employees yet" isn't an error.

@app.get("/employees")
def get_employees(
    status:str | None=None, 
    search: str | None=None,
    page:int = Query(1,ge=1),
    limit: int= Query(10,ge=1,le=100)):
    # page: int = Query(1, ge=1) is an option with a default of 1 (Query is already imported in your file). ge=1 rejects page 0 or negative with a 422. le=100 on limit stops someone asking for a million rows.

# preview:we add options that come from the URL after a ?:

# GET /employees?status=Active

# status receives the text after status=.
# = None means it's optional, so a plain GET /books still works, with status set to None.
    conn=get_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        where=" WHERE 1=1"
        params=[]
        # What where and params are

# Imagine writing a sentence in pieces. Your query has two parts:

# where is the text of the SQL. It only holds fixed pieces that you typed yourself.
# params is a list of the values that go into the %s holes, in the same order.

# WHERE 1=1 is always true. It's a starting point, so every filter can simply be added with AND, without checking which one comes first.

# where collects fixed pieces of SQL that you typed. The user's values go into the params list, never into the SQL text, which is what prevents SQL injection.
#-------------IMP for sql injection ^
# LIKE %s with %python% means "contains python". The % signs here are wildcards, and they go inside the value, not in the SQL.

# Why not put the values straight into the SQL?

# If someone sends a search like '; DROP TABLE employees; --, text joined into the SQL could be run as SQL. With %s holes and a separate params list, MySQL treats the values as plain data only. That is why only your fixed text goes into where.
        
        if search:
            where+=" and (employee_code like %s or first_name like %s or last_name like %s or email like %s)"
            params+=[f"%{search}%"]*4

        if status:
            where+=" and employment_status=%s"
            params.append(status)

        cursor.execute("select count(*) as total from employees"+ where,params)
        total=cursor.fetchone()["total"]

        # SELECT COUNT(*) AS total counts the matching rows. It returns one row, such as {"total": 25}, and ["total"] reads the number from it.

        offset=(page-1)*limit
        cursor.execute(
            "select * from employees "+where+" order by id limit %s offset %s", params + [limit,offset], 
        )
        # ORDER BY id keeps the order stable. Without it, MySQL may return rows in a different order on each page, so rows could repeat or go missing.

        # params + [limit, offset] is the same filter values plus two more for the last two %s. Two lists are joined with +.

        return {
            "total": total,
            "page": page,
            "limit":limit,
            "data": cursor.fetchall(), 
                }

#     {
#   "total": 25,
#   "page": 2,
#   "limit": 10,
#   "data": [ ...10 employees... ]
# }
# data holds the rows to put in the table.
# total is how many employees match the search and filter, across all pages. This is the important one. Her code can work out the number of pages as total / limit, rounded up, so 25 / 10 gives 3 pages.
# page and limit repeat what was asked for. They aren't strictly necessary, since she already knows what she sent. But they let the screen show "Page 2" without keeping its own copy, and they confirm the server used the values she meant (for example, if she sent a limit above 100, you'd reject it).
    except mysql.connector.Error:
        raise HTTPException(status_code=500, detail="Database error")
    finally:
        cursor.close()
        conn.close()

# Call 1: GET /books (no options)

# Both ifs are skipped, so:

# SQL:    SELECT * FROM books WHERE 1=1
# params: []

# 1=1 is always true, so every row matches. It's just a starting point, so each filter can be added with AND, without checking which one comes first.

# Call 2: GET /books?status=Available

# Only the second if runs:

# SQL:    SELECT * FROM books WHERE 1=1 AND status = %s
# params: ["Available"]

# Call 3: GET /books?search=py&status=Available

# Both ifs run, in order:

# SQL:    SELECT * FROM books WHERE 1=1 AND (title LIKE %s OR isbn LIKE %s) AND status = %s
# params: ["%py%", "%py%", "Available"]

# @app.put("/employees/{id}")
# def update_employee(id:int, emp:Empl):
#     if id not in employees:
#         raise HTTPException(status_code=404,detail="Employee ID not found.")
#     for key,existing in employees.items():
#         if key!=id and (existing.employee_code.lower()==emp.employee_code.lower() or existing.email.lower()==emp.email.lower()):
#             raise HTTPException(status_code=400,detail="Employee already exists.")
#     emp.id=id      # One more thing to decide. If the URL says /employees/1 but the body has "id": 5, the record is saved under key 1 but says it's employee 5. A simple fix is to put the URL's id into the record before saving:   emp.id=id
#     employees[id]=emp
#     return emp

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

# @app.delete("/employees/{id}", status_code=204)
# def delete_employee(id:int):
#     if id not in employees:
#         raise HTTPException(status_code=404,detail="Employee ID not found.")
#     del employees[id]
        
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