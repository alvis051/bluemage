from bluemage.config import Settings
from bluemage.main import create_app
from starlette.testclient import TestClient


def build_dist(tmp_path):
    dist = tmp_path / "dist"
    dist.mkdir()
    (dist / "index.html").write_text("<!doctype html><title>Blue Mage</title>")
    assets = dist / "assets"
    assets.mkdir()
    (assets / "app.js").write_text("console.log('app');")
    return dist


def test_api_routes_still_win_over_the_static_mount(tmp_path):
    dist = build_dist(tmp_path)
    settings = Settings(database_url=f"sqlite:///{tmp_path / 'app.db'}", frontend_dist=str(dist))
    with TestClient(create_app(settings)) as client:
        assert client.get("/health").json() == {"status": "ok", "service": "bluemage"}


def test_index_is_served_at_the_root(tmp_path):
    dist = build_dist(tmp_path)
    settings = Settings(database_url=f"sqlite:///{tmp_path / 'app.db'}", frontend_dist=str(dist))
    with TestClient(create_app(settings)) as client:
        response = client.get("/")

    assert response.status_code == 200
    assert "Blue Mage" in response.text


def test_a_client_side_route_falls_back_to_index(tmp_path):
    dist = build_dist(tmp_path)
    settings = Settings(database_url=f"sqlite:///{tmp_path / 'app.db'}", frontend_dist=str(dist))
    with TestClient(create_app(settings)) as client:
        response = client.get("/runs/some-run-id")

    assert response.status_code == 200, "React Router owns this path; a hard refresh must not 404"
    assert "Blue Mage" in response.text


def test_an_unknown_api_path_still_404s_as_json(tmp_path):
    dist = build_dist(tmp_path)
    settings = Settings(database_url=f"sqlite:///{tmp_path / 'app.db'}", frontend_dist=str(dist))
    with TestClient(create_app(settings)) as client:
        response = client.get("/api/nope")

    assert response.status_code == 404
    assert "Blue Mage" not in response.text, (
        "an unknown API path must not silently return the SPA shell"
    )


def test_the_app_starts_fine_with_no_frontend_built(tmp_path):
    settings = Settings(database_url=f"sqlite:///{tmp_path / 'app.db'}", frontend_dist=None)
    with TestClient(create_app(settings)) as client:
        assert client.get("/health").status_code == 200


def test_a_traversal_attempt_cannot_escape_the_dist_directory(tmp_path):
    dist = build_dist(tmp_path)
    secret = tmp_path / "secret.txt"
    secret.write_text("this must never be served")
    settings = Settings(database_url=f"sqlite:///{tmp_path / 'app.db'}", frontend_dist=str(dist))
    with TestClient(create_app(settings)) as client:
        response = client.get("/%2e%2e/secret.txt")

    assert "this must never be served" not in response.text


def test_a_missing_static_asset_returns_the_error_contract(tmp_path):
    dist = build_dist(tmp_path)
    settings = Settings(database_url=f"sqlite:///{tmp_path / 'app.db'}", frontend_dist=str(dist))
    with TestClient(create_app(settings)) as client:
        response = client.get("/assets/does-not-exist.js")

    assert response.status_code == 404
    body = response.json()
    assert set(body) == {"code", "message", "details"}


def test_the_bundled_dashboard_is_served_when_no_dist_is_configured(tmp_path, monkeypatch):
    # A wheel ships the built dashboard inside the package, so `pip install bluemage`
    # serves the full app with no BLUEMAGE_FRONTEND_DIST.
    monkeypatch.setattr("bluemage.main.BUNDLED_DASHBOARD", build_dist(tmp_path))
    settings = Settings(database_url=f"sqlite:///{tmp_path / 'app.db'}", frontend_dist=None)
    with TestClient(create_app(settings)) as client:
        response = client.get("/runs/anything")

    assert response.status_code == 200
    assert "Blue Mage" in response.text


def test_a_configured_dist_wins_over_the_bundled_dashboard(tmp_path, monkeypatch):
    bundled = tmp_path / "bundled"
    bundled.mkdir()
    (bundled / "index.html").write_text("bundled")
    monkeypatch.setattr("bluemage.main.BUNDLED_DASHBOARD", bundled)
    dist = build_dist(tmp_path)
    settings = Settings(database_url=f"sqlite:///{tmp_path / 'app.db'}", frontend_dist=str(dist))
    with TestClient(create_app(settings)) as client:
        assert "Blue Mage" in client.get("/").text
