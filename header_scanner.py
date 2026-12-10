import requests

url = input("Enter URL (with https://): ").strip()
missing_count = 0
security_headers = [
    "Strict-Transport-Security",
    "Content-Security-Policy",
    "X-Frame-Options",
    "X-Content-Type-Options",
    "Referrer-Policy",
]

try:
    response = requests.get(url, timeout=5)
    print(f"\nStatus Code: {response.status_code}")
    print(f"Server: {response.headers.get('Server', 'Hidden')}\n")
    for header in security_headers:
        value = response.headers.get(header)
        if value:
            print(f"[OK] {header}: {value}")
        else:
            print(f"[MISSING] {header}")
            missing_count +=1
    print("missing_count = ",missing_count)

except requests.exceptions.RequestException as error:
    print(f"Error connecting to site: {error}")