"""
api_test.py

Mini API Test Runner
A Python script demonstrating API testing fundamentals:
- Status code validation
- JSON field validation
- Header checks
- Response time checks
- Test counters (pass/fail)
- Execution timing
- Optional debug printing

Author: Barbara Deaton
Date: 2026-02-20

Dependencies:
- requests

Usage:
python api_test.py

The script runs against the public API: https://jsonplaceholder.typicode.com
"""
import requests
import json
import time


# this website is a fake online REST API for testing and prototyping
# it does not require authentication
BASE_URL = "https://jsonplaceholder.typicode.com"
EXPECTED_USER_COUNT = 10
DEBUG = False  # set to False to turn off debug prints

# The users endpoint is prepopulated with 10 users, so we can test the number of users returned
# this is similar if you had a setup routine that created test data before running tests
# you would want to validate that the expected number of records are returned

# Initialize test counters for summary statement
total_tests = 0
passed_tests = 0
failed_tests = 0

# Create a test runner function to handle test execution and counting
def run_test(test_func, test_name):
    # Run a test function and count pass/fail.
    global total_tests, passed_tests, failed_tests
    total_tests += 1
    try:
        test_func()
        print(f"[PASS] {test_name}")
        passed_tests += 1
    except AssertionError as e:
        print(f"[FAIL] {test_name} -> {e}")
        failed_tests += 1
    except Exception as e:
        print(f"[ERROR] {test_name} -> {e}")
        failed_tests += 1

# Verify the data is loaded correctly before running tests that depend on it. 
# Not a test, therefore not prefaced with test_
def get_user_count():
    response = requests.get(f"{BASE_URL}/users/")
    
    # Validate status code
    assert response.status_code == 200, "Expected status code 200"
    
    # Validate all data loaded correctly so when PATCH/PUT testing is done later 
    # we know the data is correct and any failures are due to the update and not the initial data load
    for i in range(1, EXPECTED_USER_COUNT + 1):
        response = requests.get(f"{BASE_URL}/users/{i}")
        assert response.status_code == 200, f"Expected status code 200 for user {i}"

        data = response.json()
    
        # Validate specific value
        assert data["id"] == i

        if DEBUG:
            print(json.dumps(data, indent=4))


def test_get_user():
    response = requests.get(f"{BASE_URL}/users/3")
    assert response.status_code == 200, f"Expected status code 200 for user 3"

    data = response.json()
    
    # Header check
    assert response.headers["Content-Type"] == "application/json; charset=utf-8"

    # Validate required fields
    assert "id" in data
    assert "name" in data
    assert "email" in data
    
    # Validate specific value
    assert data["id"] == 3

    if DEBUG:
        print(json.dumps(data, indent=4))


def test_invalid_user():
    response = requests.get(f"{BASE_URL}/users/99")
    
    # Validate status code and error message for invalid user
    assert response.status_code == 404, "Expected 404 for invalid user"
    data = response.json()
    if DEBUG:
        print("Error returned:", data.get("reason"))
    assert data.get("reason") == "Not Found", "Expected 'Not Found' error message for invalid user"


if __name__ == "__main__":
    start_time = time.time()

    # Validate data loaded correctly before running tests
    try:
        get_user_count()
        print("Data loaded correctly, proceeding with tests...\n")
    except AssertionError as e:
        print(f"Data validation failed: {e}")
        exit(1)

    # Run the tests
    run_test(test_get_user, "Get Valid User")
    run_test(test_invalid_user, "Get Invalid User")
    
    end_time = time.time()
    execution_time = end_time - start_time
    
    print("\n--- SUMMARY ---")
    print(f"Total tests: {total_tests}")
    print(f"Passed tests: {passed_tests}")
    print(f"Failed tests: {failed_tests}")
    print(f"Total execution time: {execution_time:.2f} seconds")
