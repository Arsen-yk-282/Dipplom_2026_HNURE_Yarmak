from backend.app import app

def test_search_works():
    client = app.test_client()
    response = client.get('/api/search?q=AI')
    assert response.status_code == 200
    data = response.get_json()
    assert 'results' in data
