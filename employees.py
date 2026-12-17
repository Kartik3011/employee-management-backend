employees={}
start=True
while(start):
    print("1. Add Employee")
    print("2. Show Employees")
    print("3. Exit")
    choice=input("Enter your choice: ")
    if choice=="1":
        emp_id=input("Enter Employee ID: ")
        if emp_id in employees:
            print("Employee ID already exists. Please enter a unique ID.")
            continue
        emp_name=input("Enter Employee Name: ")
        emp_salary=float(input("Enter Employee Salary: "))
        employees[emp_id]={"Name":emp_name,"Salary":emp_salary}
    elif choice=="2":
        if len(employees)==0:
            print("No employees found.")
        else:
            for k,v in employees.items():
                print(f"Employee ID: {k}, Name: {v['Name']}, Salary: {v['Salary']}")
    elif choice=="3":
        start=False
        print("Exiting the program.")
    else:
        print("Invalid choice. Please try again.")