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
        emp_salary=float(input("Enter Employee Salary: "))
        if emp_salary < 0:
            print("\nInvalid salary. Please enter a positive number.")
            continue
        employees[emp_id]={"Name":emp_name,"Salary":emp_salary}

    elif choice=="2":
        if len(employees)==0:
            print("No employees found.")
        else:
            for k,v in employees.items():
                print(f"Employee ID: {k}, Name: {v['Name']}, Salary: {v['Salary']}")

    elif choice=="3":
        emp_id=input("Enter employee ID to search: ")
        emp = employees.get(emp_id)
        if emp is None:
            print("\nEmployee not found.")
        else:
            print(f"Employee ID: {emp_id}, Name: {emp['Name']}, Salary: {emp['Salary']}")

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
            print("3. Both Name and Salary")
            new_choice=input("Enter your choice (1, 2, or 3): ")
            if new_choice=="1":
                new_name=input("Enter new name: ")
                employees[emp_id]["Name"]=new_name
            elif new_choice=="2":
                new_salary=float(input("Enter new salary: "))
                if new_salary <0:
                    print("\nInvalid salary. Please enter a positive number.")
                    continue
                employees[emp_id]["Salary"]=new_salary
            elif new_choice=="3":
                new_name=input("Enter new name: ")
                new_salary=float(input("Enter new salary: "))
                if new_salary <0:
                    print("\nInvalid salary. Please enter a positive number.")
                    continue
                employees[emp_id]["Name"]=new_name
                employees[emp_id]["Salary"]=new_salary
            else:
                print("Invalid choice.")

        else:
            print("Employee not found.")
            continue
    elif choice=="5":
        emp_id=input("Enter employee ID to delete: ")
        if emp_id not in employees:
            print("Employee not found.")
        else:
            print(f"Are you sure you want to delete employee with ID {emp_id}? (Yes/No): ")
            if input().lower() == "yes":
                del employees[emp_id]
                print(f"Employee with ID {emp_id} has been deleted.")
            else:
                print("Employee not deleted.")
    elif choice=="6":
        start=False
        print("\nExiting the program.")
    else:
        print("\nInvalid choice. Please try again.")