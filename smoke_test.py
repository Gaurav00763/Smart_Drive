from app import app

client = app.test_client()
paths = ['/', '/vehicles/', '/login/', '/register/']
for p in paths:
    r = client.get(p)
    print(p, r.status_code)

# Try a non-existent vehicle detail (should redirect or 302/200 depending)
r = client.get('/vehicle/9999/')
print('/vehicle/9999/', r.status_code)
