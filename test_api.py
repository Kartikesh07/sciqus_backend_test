import requests
import json

BASE_URL = "http://127.0.0.1:5000"

def run_test():
    print("--- 1. Testing Admin Login ---")
    login_payload = {"email": "admin@test.com", "password": "admin123"}
    
    response = requests.post(f"{BASE_URL}/login", json=login_payload)
    data = response.json()
    
    print(f"Status: {response.status_code}")
    print(f"Response: {data}")

    if response.status_code != 200:
        print("Login failed, stopping test.")
        return

    # We grab the role from the login response to use for authorization
    user_role = data['role'] 

    print("\n--- 2. Testing Add Student (Authorized) ---")
    student_payload = {
        "name": "John Doe",
        "email": "john.doe@example.com",
        "password": "secretpass",
        "course_id": 1  # We know Course ID 1 exists from init_db.py
    }
    # We pass the 'Role' in the header to simulate being an Admin
    headers = {"Role": user_role}
    
    response = requests.post(f"{BASE_URL}/students", json=student_payload, headers=headers)
    print(f"Status: {response.status_code}")
    print(f"Response: {response.json()}")

    print("\n--- 3. Testing Get All Students ---")
    response = requests.get(f"{BASE_URL}/students")
    print(f"Status: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")

if __name__ == "__main__":
    run_test()