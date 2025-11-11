from app import app

client = app.test_client()
# login as admin
resp = client.post('/admin/', data={'username':'admin','password':'admin123'}, follow_redirects=True)
print('/admin/ login status', resp.status_code)
print('Contains All Bookings?', b'All Bookings' in resp.data)
# fetch admin dashboard directly
resp2 = client.get('/admin_dashboard/')
print('/admin_dashboard/ status', resp2.status_code)
print('Sample snippet:', resp2.data.decode('utf-8')[:300])
