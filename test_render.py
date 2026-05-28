from app import app

with app.app_context():
    with app.test_client() as client:
        # First log in the user
        login_response = client.post('/login', data={
            'username': 'alex',
            'password': 'password'
        }, follow_redirects=True)
        print(f"Login status: {login_response.status_code}")

        # Test dashboard
        response = client.get('/')
        if response.status_code == 500:
            print("Dashboard error detected:")
            print(response.data[:2000].decode('utf-8'))
        else:
            print(f"Dashboard status: {response.status_code}")

        # Test income page
        response = client.get('/income')
        print(f"Income page status: {response.status_code}")
        
        # Test expenses page
        response = client.get('/expenses')
        print(f"Expenses page status: {response.status_code}")
        
        # Test settings page
        response = client.get('/settings')
        print(f"Settings page status: {response.status_code}")
