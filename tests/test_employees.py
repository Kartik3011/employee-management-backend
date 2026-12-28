import pytest # pytest is the tool that finds and runs your tests.
from fastapi.testclient import TestClient # TestClient is a fake browser that sends requests straight to your app, so you don't need uvicorn running.
from main import app # brings in your FastAPI app from main.py.

client=TestClient(app)

# This creates the fake browser. Every test uses client.post(...), client.get(...) and so on.
# TestClient(app) calls your app directly, as if a browser were sending requests. You don't need uvicorn running.
# pytest runs every function named test_... in files named test_...py.

EMP={
  "employee_code": "E106",
  "first_name": "Test",
  "last_name": "Ing",
  "email": "vikram.rao@example.com",
  "phone": "9833445566",
  "date_of_birth": "1996-01-30",
  "gender": "Male",
  "designation": "DevOps Engineer",
  "date_of_joining": "2024-11-04",
  "employment_type": "Full-time",
  "employment_status": "Active",
  "salary": 72000.00,
  "address": "9 Civil Lines, Jaipur",
  "staus":"Active"
}

@pytest.fixture # A fixture (@pytest.fixture) is setup and cleanup shared by tests.
def employee():
    response=client.post("/employees",json=EMP)  # SETUP: create an EMP dict
    created=response.json
    yield created  # hand it to the test
    client.delete(f"/employees/{created['id']}")  # CLEANUP: delete it

    # client.post(url, json=...) sends a POST with a JSON body.

    # The code before yield creates an employee, and the test receives it as the employee argument. The code after yield deletes it, even if the test failed. This keeps your database clean and stops leftover rows from breaking the next run with a false 400.

# IMPP: YIELD
# yield is like return, with one difference: it pauses the function instead of ending it.

# Everything before yield runs first (create the book).
# yield created hands the book to the test, and the fixture pauses.
# The test runs.
# When the test finishes, pytest comes back and runs everything after yield (delete the book).
# ===============================================
# def with_return():
#     return 5
#     print("never runs")     # code after return is skipped

# def with_yield():
#     yield 5
#     print("runs later")     # runs after the test finishes

def test_employee_create_returns_201(emp):
    assert emp["first_name"]=="Test"
    assert "first_name" in emp
    # means firstname must exist in dictionary emp
# assert says "this must be true". If it's true, nothing happens and the test passes. If it's false, the test fails and pytest shows what went wrong.

# pytest runs every function whose name starts with test_. Each one follows the same pattern:

# Arrange: prepare the data.
# Act: call the API.
# Assert: check the result.

def test_duplicate_emp_returns_400()


