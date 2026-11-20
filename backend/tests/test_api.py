import pytest
from fastapi.testclient import TestClient
from app.main import app

@pytest.fixture(scope="module")
def client():
    with TestClient(app) as c:
        yield c

def test_health_check(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "HEALTHY"

def test_get_trends(client):
    response = client.get("/api/v1/trends")
    assert response.status_code == 200
    trends = response.json()
    assert len(trends) > 0
    assert "trend_score" in trends[0]
    assert "velocity_score" in trends[0]

def test_get_channels(client):
    response = client.get("/api/v1/channels")
    assert response.status_code == 200
    channels = response.json()
    assert len(channels) > 0

def test_providers_health(client):
    response = client.get("/api/v1/providers/health")
    assert response.status_code == 200
    data = response.json()
    assert "antigravity_cli" in data
    assert "gemini" in data
    assert "grok" in data
    assert data["antigravity_cli"]["status"] == "HEALTHY"

def test_prompt_refinement(client):
    payload = {
        "prompt": "Cyberpunk programmer working with holographic displays",
        "style_preset": "Cinematic",
        "aspect_ratio": "16:9"
    }
    response = client.post("/api/v1/video-lab/refine-prompt", json=payload)
    assert response.status_code == 200
    res_data = response.json()
    assert "refined_prompt" in res_data
    assert "camera_movement" in res_data

def test_dynamic_models_discovery(client):
    # Test GET /api/v1/providers/models
    response = client.get("/api/v1/providers/models")
    assert response.status_code == 200
    models_map = response.json()
    assert "antigravity_cli" in models_map
    assert "gemini" in models_map
    assert "grok" in models_map
    assert len(models_map["antigravity_cli"]) > 0

    # Test GET /api/v1/providers/{provider_key}/models
    gemini_resp = client.get("/api/v1/providers/gemini/models")
    assert gemini_resp.status_code == 200
    gemini_models = gemini_resp.json()
    assert len(gemini_models) > 0
    assert any("gemini" in m["id"] for m in gemini_models)

def test_set_active_model(client):
    payload = {
        "provider_key": "antigravity_cli",
        "model_id": "claude-sonnet-4-6"
    }
    response = client.post("/api/v1/providers/set-active-model", json=payload)
    assert response.status_code == 200
    res_data = response.json()
    assert res_data["status"] == "SUCCESS"
    assert res_data["active_model"] == "claude-sonnet-4-6"
