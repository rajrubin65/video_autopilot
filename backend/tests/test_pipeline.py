import os
import pytest
from fastapi.testclient import TestClient
from app.main import app

@pytest.fixture(scope="module")
def client():
    with TestClient(app) as c:
        yield c

def test_full_creator_workflow(client):
    # 1. Discover trends
    trends_resp = client.get("/api/v1/trends")
    assert trends_resp.status_code == 200
    trends = trends_resp.json()
    assert len(trends) > 0
    selected_trend = trends[0]
    trend_id = selected_trend["id"]

    # 2. Analyze trend strategy
    analysis_resp = client.post(f"/api/v1/trends/{trend_id}/analyze")
    assert analysis_resp.status_code == 200
    analysis = analysis_resp.json()
    assert "hook_analysis" in analysis
    assert "creation_potential_score" in analysis

    # 3. Generate script from trend
    script_payload = {
        "trend_id": trend_id,
        "target_platform": "YouTube",
        "video_format": "Long-form",
        "target_duration": "10 min",
        "tone": "Cinematic & Authoritative"
    }
    script_resp = client.post("/api/v1/scripts/generate", json=script_payload)
    assert script_resp.status_code == 200
    script = script_resp.json()
    assert len(script["scenes"]) > 0
    script_id = script["id"]

    # 4. Approve script
    approve_resp = client.post(f"/api/v1/scripts/{script_id}/approve")
    assert approve_resp.status_code == 200
    assert approve_resp.json()["status"] == "APPROVED"

    # 5. Convert approved script to Video Project
    project_resp = client.post(f"/api/v1/video-lab/projects/from-script/{script_id}")
    assert project_resp.status_code == 200
    project = project_resp.json()
    assert len(project["scenes"]) > 0
    project_id = project["id"]

    # 6. Generate first scene asset & FFmpeg clip
    first_scene_id = project["scenes"][0]["id"]
    scene_gen_resp = client.post(f"/api/v1/video-lab/scenes/{first_scene_id}/generate")
    assert scene_gen_resp.status_code == 200
    gen_scene = scene_gen_resp.json()
    assert gen_scene["status"] == "COMPLETED"
    assert gen_scene["reference_image_url"] is not None
    assert gen_scene["generated_video_url"] is not None

    # 7. Render final project with FFmpeg
    render_resp = client.post(f"/api/v1/video-lab/projects/{project_id}/render")
    assert render_resp.status_code == 200
    rendered_project = render_resp.json()
    assert rendered_project["status"] == "READY_FOR_REVIEW"
    assert rendered_project["rendered_video_url"] is not None
    assert rendered_project["thumbnail_url"] is not None
