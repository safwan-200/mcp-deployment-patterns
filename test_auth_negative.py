import httpx

URL = "http://127.0.0.1:8001/mcp"


def test_missing_token():
    response = httpx.get(URL, timeout=10)
    assert response.status_code == 401
    print("PASS: Missing token rejected (HTTP 401)")


def test_invalid_token():
    response = httpx.get(
        URL,
        headers={"Authorization": "Bearer invalid-test-token"},
        timeout=10
    )
    assert response.status_code == 401
    print("PASS: Invalid token rejected (HTTP 401)")


if __name__ == "__main__":
    test_missing_token()
    test_invalid_token()
    print("All negative authentication tests passed.")
