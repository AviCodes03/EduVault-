
from getpass import getpass
from supabase import create_client
from app.database import SUPABASE_URL, SUPABASE_KEY
import requests

email = input("Supabase test email: ")
password = getpass("Supabase test password: ")

client = create_client(SUPABASE_URL, SUPABASE_KEY)

response = client.auth.sign_in_with_password({
    "email": email,
    "password": password
})

token = response.session.access_token

print("\nLogin successful!")
print("\nYour access token:\n")
print(token)

api_response = requests.get(
    "http://127.0.0.1:8000/api/me",
    headers={"Authorization": f"Bearer {token}"}
)

print("\nAPI Status:", api_response.status_code)
print("API Response:", api_response.json())
