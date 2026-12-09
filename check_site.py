import requests

url = input("Your url :-")
response = requests.get(url)
print("Status Code",response.status_code)
print("Server:",response.headers.get("Server"))
print("Content-Type",response.headers.get("Content-Type"))