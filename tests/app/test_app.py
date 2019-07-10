from flask import request

def test_homepage(client):
    response = client.get('/', follow_redirects=True)
    assert response.status_code == 200
