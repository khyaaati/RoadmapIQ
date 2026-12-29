import pytest

from roadmapiq.web import create_app


@pytest.fixture
def client(tmp_path):
    return create_app(f"sqlite:///{tmp_path / 'test.db'}").test_client()


def test_pages_and_exports_load(client):
    for path in ("/", "/features/1", "/features/new", "/report.md", "/roadmap.csv"):
        assert client.get(path).status_code == 200


def test_empty_database_loads(tmp_path):
    app = create_app(f"sqlite:///{tmp_path / 'empty.db'}", sample=False)
    assert app.test_client().get("/").status_code == 200


def test_add_feature_then_feedback_and_signal(client):
    made = client.post("/features/new", data={"name": "<b>New</b>", "effort_weeks": "2", "okr_1": "3"})
    url = made.headers["Location"]
    client.post(url + "/feedback", data={"team": "Sales", "rating": "5"})
    client.post(url + "/signals", data={"source": "Survey", "strength": "4"})
    page = client.get(url).text
    assert "&lt;b&gt;New&lt;/b&gt;" in page and "Sales: 5/5" in page and "Survey" in page


@pytest.mark.parametrize("query", ["okr=abc", "okr=nan", "capacity=0", "okr=0&stakeholder=0&market=0&ease=0"])
def test_bad_settings_are_rejected(client, query):
    assert client.get("/?" + query).status_code == 400


def test_bad_posts_are_rejected(client):
    assert client.post("/features/1/feedback", data={"team": "Sales", "rating": "9"}).status_code == 400
    assert client.post("/features/999/feedback", data={"team": "Sales", "rating": "3"}).status_code == 404
    assert client.post("/features/new", data={"name": "Dark mode", "effort_weeks": "2"}).status_code == 400
    assert client.post("/features/new", headers={"Origin": "http://evil.test"}).status_code == 403
