"""
Unit tests for FastAPI application
"""
import pytest
from fastapi.testclient import TestClient
from app import app


@pytest.fixture
def client():
    """Create a test client for the FastAPI app"""
    return TestClient(app)


def test_home_route(client):
    """Test the home route returns 200 and correct message"""
    response = client.get('/')
    assert response.status_code == 200
    assert response.json()["message"] == "Hello, FastAPI! Welcome to my Cloud Run app."
    assert response.json()["status"] == "running"


def test_home_route_content_type(client):
    """Test the home route returns JSON content type"""
    response = client.get('/')
    assert response.status_code == 200
    assert 'application/json' in response.headers['content-type']


def test_health_endpoint(client):
    """Test the health check endpoint"""
    response = client.get('/health')
    assert response.status_code == 200
    assert response.json()["status"] == "OK"
    assert response.json()["health"] == "healthy"


def test_status_endpoint(client):
    """Test the status endpoint"""
    response = client.get('/api/v1/status')
    assert response.status_code == 200
    assert response.json()["status"] == "operational"
    assert response.json()["version"] == "1.0.0"


def test_app_is_running(client):
    """Test that the app responds to requests"""
    response = client.get('/')
    assert response.status_code == 200
    assert response.json() is not None
