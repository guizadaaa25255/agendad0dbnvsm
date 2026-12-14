import pytest
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_generate_ai_captions_endpoint():
    payload = {
        "topic": "praia de ferias",
        "tone": "engaging",
        "use_emojis": True,
        "use_hashtags": False,
        "include_cta": True
    }
    response = client.post("/api/ai/generate-captions", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert "captions" in data
    assert len(data["captions"]) == 3
    for cap in data["captions"]:
        assert isinstance(cap, str)
        assert len(cap) > 10


def test_generate_ai_captions_different_tones():
    tones = ["lifestyle", "aesthetic", "inspirational", "funny", "mysterious"]
    for tone in tones:
        res = client.post("/api/ai/generate-captions", json={"topic": "teste", "tone": tone})
        assert res.status_code == 200
        assert len(res.json()["captions"]) == 3


def test_ai_training_get_and_update():
    res_get = client.get("/api/ai/training")
    assert res_get.status_code == 200
    data = res_get.json()
    assert "persona_prompt" in data
    assert "examples_text" in data
    assert "forbidden_words" in data
    assert "gemini_api_key" not in data

    res_put = client.put("/api/ai/training", json={
        "persona_prompt": "Frases bem curtinhas e naturais.",
        "examples_text": "Boa tarde mores!\nTreino pago!",
        "forbidden_words": "proibida1, proibida2",
        "auto_3d_title": True,
        "preferred_3d_font": "mfslots",
    })
    assert res_put.status_code == 200
    updated = res_put.json()
    assert updated["persona_prompt"] == "Frases bem curtinhas e naturais."
    assert updated["preferred_3d_font"] == "mfslots"


def test_ai_analyze_media_endpoint(monkeypatch):
    # Evita chamada externa de rede no teste unitário mockando requests.post
    import app.ai_caption as ai_mod

    class FakeResp:
        status_code = 200
        def json(self):
            return {
                "candidates": [{
                    "content": {
                        "parts": [{
                            "text": '{"caption": "Selfie no espelho hj rs 😘✨ #ignorar", "title_3d": "BOA TARDE", "detected_scene": "selfie no espelho"}'
                        }]
                    }
                }]
            }

    monkeypatch.setattr(ai_mod.requests, "post", lambda *a, **kw: FakeResp())
    monkeypatch.setattr(ai_mod, "GEMINI_API_KEY", "test-fake-key")

    png_bytes = bytes.fromhex(
        "89504e470d0a1a0a0000000d49484452000000010000000108060000001f15c489"
        "0000000a49444154789c63000100000500010d0a2db40000000049454e44ae426082"
    )
    res = client.post(
        "/api/ai/analyze-media",
        files={"file": ("selfie.png", png_bytes, "image/png")},
        data={"scheduled_time": "2026-12-15T15:30", "recent_captions": '["Outra legenda"]'},
    )
    assert res.status_code == 200
    body = res.json()
    assert "Selfie no espelho" in body["caption"]
    assert "#ignorar" not in body["caption"]
    assert body["title_3d"] == "BOA TARDE"
    assert "<tg-emoji" in body["title_3d_html"]
    assert body["detected_scene"] == "selfie no espelho"


def test_frontend_app_js_has_valid_syntax():
    import shutil
    import subprocess
    from pathlib import Path

    node_bin = shutil.which("node")
    if not node_bin:
        pytest.skip("Node.js não instalado neste ambiente")
    js_path = Path(__file__).resolve().parent.parent / "app" / "static" / "js" / "app.js"
    res = subprocess.run([node_bin, "--check", str(js_path)], capture_output=True, text=True)
    assert res.returncode == 0, f"Erro de sintaxe em app.js:\n{res.stderr}"
