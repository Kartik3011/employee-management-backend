import re   # regular expression module 
            # Loads python's pattern matching tools to validate phone numbers

def validate_phone(phone):
    if not re.fullmatch(r"\d{10}",phone): # \d means one digit, {10} means exactly 10 digits, fullmatch ensures the entire string matches the pattern
        raise ValueError("Invalid phone number. Please enter a 10-digit number.")
# 'r' Tells Python not to interpret backslashes as Python escape sequences

def validate_email(email):
    if not re.fullmatch(r"[^@]+@[^@]+\.[^@]+", email):  # Basic email validation pattern
        raise ValueError("\nInvalid email address. Please enter a valid email.")

def email_taken(email, skip_id=None): # skip_id=emp_id will  be called so keeping your own email isn't flagged as a duplicate.
    for k,v in employees.items():
        if v.email.strip().lower()==email.strip().lower() and k!=skip_id: # i.e. ignore the email im already editing
            raise ValueError("\nDuplicate email found. Please try again.")


class Employee:
    def __init__(self, emp_id, name, salary, phone, email):
        if not name:
            raise ValueError("Name cannot be empty. Error filling the name field.")
        if salary<0:
            raise ValueError("Salary cannot be negative. Error filling the salary field.")
        
        self.emp_id=emp_id
        self.name=name
        self.salary=salary
        
        validate_phone(phone)
        self.phone=phone
       
        validate_email(email)
        self.email=email.strip().lower()    

        # The class shouldn't know about the dictionary. Employee describes one employee. email_taken has to look through all employees in employees, so it belongs with the code that manages the collection, which is the menu part for now. If __init__ read employees, the class would only work in a file that happens to have that dictionary.
        # which is why we dont add email_taken in employee class
        
employees={}
start=True
while(start):
    print("\nEmployee Management System")
    print("1. Add Employee")
    print("2. Show Employees")
    print("3. Search Employee")
    print("4. Update Employee")
    print("5. Delete Employee")
    print("6. Exit")
    
    choice=input("\nEnter your choice: ")

    if choice=="1":
        emp_id=input("Enter Employee ID: ")
        if emp_id in employees:
            print("Employee ID already exists. Please enter a unique ID.")
            continue
        emp_name=input("Enter Employee Name: ")
        
        
        try:
            emp_salary=float(input("Enter Employee Salary: "))
            emp_phone=input("Enter Employee Phone Number: ")
            emp_email=input("Enter Employee E-Mail: ")
            
            empl=Employee(emp_id, emp_name, emp_salary, emp_phone, emp_email)
            email_taken(emp_email)
            employees[emp_id]=empl

            print("\nEmployee added successfully.")

        except ValueError as e:
            print(e)

    elif choice=="2":
        if len(employees)==0:
            print("\nNo employees found.")
        else:
            for k,v in employees.items():
                print(f"Employee ID: {k}, Name: {v.name}, Salary: {v.salary}, Phone: {v.phone}, E-Mail: {v.email}")

    elif choice=="3":
            emp_id=input("Enter employee ID to search: ")
            emp = employees.get(emp_id)
            if emp is None:
                print("\nEmployee not found.")
            else:
                print(f"Employee ID: {emp_id}, Name: {emp.name}, Salary: {emp.salary}, Phone: {emp.phone}, E-Mail: {emp.email}")

    # elif choice=="3":
    #     emp_id=input("Enter employee ID to search: ")
    #     emp = employees.get(emp_id)
    #     if emp is None:
    #         print("\nEmployee not found.")
    #     else:
    #         print(f"Employee ID: {emp_id}, Name: {emp['Name']}, Salary: {emp['Salary']}")

        # if len(employees)==0:
        #     print("No employees found.")
        # else:
        #     if emp_id in employees:
        #         print(f"Employee ID: {emp_id}, Name: {employees[emp_id]['Name']}, Salary: {employees[emp_id]['Salary']}")
        #     else:
        #         print("Employee not found.")
    
    elif choice=="4":
        emp_id = input("Enter employee ID to update: ")
        if emp_id in employees:
            print("Enter what you want to update:")
            print("1. Name")
            print("2. Salary")
            print("3. Phone")
            print("4. E-Mail")
            print("5. All (Name, Salary, Phone, E-Mail)")
            print("6. Go Back")

            new_choice=input("\nEnter your choice (1, 2, 3, 4, 5 or 6): ")

            try:
                if new_choice=="1":
                    new_name=input("Enter new name: ")
                    if not new_name:
                        raise ValueError("Name cannot be empty.")
                    employees[emp_id].name=new_name

                elif new_choice=="2":
                    new_salary=float(input("Enter new salary: "))
                    if new_salary <0:
                        raise ValueError("Invalid salary. Please enter a positive number.")
                    employees[emp_id].salary=new_salary

                elif new_choice=="3":
                    new_phone=input("Enter new Phone Number: ")
                    validate_phone(new_phone)
                    employees[emp_id].phone=new_phone

                elif new_choice=="4":
                    new_email=input("Enter new E-Mail: ").strip().lower()
                    validate_email(new_email)
                    email_taken(new_email,skip_id=emp_id)
                    employees[emp_id].email=new_email

                elif new_choice=="5":
                    new_name=input("Enter new name: ")
                    if not new_name:
                        raise ValueError("Name cannot be empty.")
                    new_salary=float(input("Enter new salary: "))
                    new_phone=input("Enter new Phone Number: ")
                    validate_phone(new_phone)
                    new_email=input("Enter new E-Mail: ").strip().lower()
                    validate_email(new_email)
                    email_taken(new_email,skip_id=emp_id)

                    if new_salary <0:
                        raise ValueError("Invalid salary. Please enter a positive number.")
                    employees[emp_id].name=new_name
                    employees[emp_id].salary=new_salary
                    employees[emp_id].phone=new_phone
                    employees[emp_id].email=new_email

                elif new_choice=="6":
                    continue

                else:
                    print("\nInvalid choice.")
                    
            except ValueError as e:
                print(f"Error filling the selected field: {e}")

        else:
            print("\n Employee not found.")

    elif choice=="5":
        emp_id=input("Enter employee ID to delete: ")
        if emp_id not in employees:
            print("\nEmployee not found.")
        else:
            print(f"Are you sure you want to delete employee with ID {emp_id}? (Yes/No): ")
            if input().lower() == "yes":
                del employees[emp_id]
                print(f"Employee with ID {emp_id} has been deleted.")
            else:
                print("\nEmployee not deleted.")

    elif choice=="6":
        start=False
        print("\nExited the program.")
    else:
        print("\nInvalid choice. Please try again.")

