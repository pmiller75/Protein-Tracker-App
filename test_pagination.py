
import requests

BASE_URL = "http://127.0.0.1:5000/api"

TOKEN = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiI5Iiwicm9sZSI6InVzZXIiLCJleHAiOjE3OTc0MjgzNTF9.l4ymJuxEHNdccIyv4wC_CcdlOor7GBR4QC1CtkbIQGk"

headers = {
    "Authorization": f"Bearer {TOKEN}",
    "Content-Type": "application/json"
}

# STEP 1: Create 11 food entries
print("\n========== CREATING FOOD ENTRIES ==========")

for i in range(11):
    data = {
        "name": f"Pagination Test Food {i + 1}",
        "protein_grams": 15,
        "quantity": 1,
        "serving_unit": "serving",
        "notes": "Pagination testing"
    }

    response = requests.post(
        f"{BASE_URL}/food-entries",
        json=data,
        headers=headers
    )

    print(f"Food {i + 1}: {response.status_code}")
    print(response.text)


# STEP 2: Test Page 1
print("\n========== PAGE 1 ==========")

response = requests.get(
    f"{BASE_URL}/food-entries?page=1&per_page=5",
    headers=headers
)

print(response.status_code)
print(response.json())


# STEP 3: Test Last Page (Page 3)
print("\n========== LAST PAGE (PAGE 3) ==========")

response = requests.get(
    f"{BASE_URL}/food-entries?page=3&per_page=5",
    headers=headers
)

print(response.status_code)
print(response.json())


# STEP 4: Test Past the Last Page (Page 4)
print("\n========== PAST LAST PAGE (PAGE 4) ==========")

response = requests.get(
    f"{BASE_URL}/food-entries?page=4&per_page=5",
    headers=headers
)

print(response.status_code)
print(response.json())


# STEP 5: Test Invalid per_page = 0
print("\n========== INVALID PER_PAGE (0) ==========")

response = requests.get(
    f"{BASE_URL}/food-entries?page=1&per_page=0",
    headers=headers
)

print(response.status_code)
print(response.text)

