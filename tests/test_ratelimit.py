from fastapi import Depends, FastAPI
from fastapi.testclient import TestClient

from app.ratelimit import limit_by_ip, limit_by_user


def make_app():
    app = FastAPI()

    @app.get("/ip", dependencies=[Depends(limit_by_ip(2, 60))])
    def by_ip():
        return {"ok": True}

    @app.get("/user", dependencies=[Depends(limit_by_user(2, 60))])
    def by_user():
        return {"ok": True}

    return app


def test_limit_by_ip_blocks_the_third_call():
    client = TestClient(make_app())
    codes = [client.get("/ip").status_code for _ in range(3)]
    assert codes == [200, 200, 429]


def test_limit_by_user_counts_each_user_separately(token_for):
    client = TestClient(make_app())
    asha = token_for("asha", "analyst")
    codes = [client.get("/user", headers=asha).status_code for _ in range(3)]
    assert codes == [200, 200, 429]
    assert client.get("/user", headers=token_for("ravi", "reviewer")).status_code == 200