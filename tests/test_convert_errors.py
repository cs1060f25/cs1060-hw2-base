def _payload(input_value, input_type, output_type):
    return {"input": input_value, "inputType": input_type, "outputType": output_type}


def test_invalid_input_type(client):
    resp = client.post("/convert", json=_payload("10", "roman", "decimal"))
    data = resp.get_json()
    assert resp.status_code == 200
    assert data["result"] is None
    assert "Invalid input type" in data["error"]


def test_invalid_output_type(client):
    resp = client.post("/convert", json=_payload("10", "decimal", "float"))
    data = resp.get_json()
    assert resp.status_code == 200
    assert data["result"] is None
    assert "Invalid output type" in data["error"]


def test_invalid_binary_input(client):
    resp = client.post("/convert", json=_payload("10201", "binary", "decimal"))
    data = resp.get_json()
    assert resp.status_code == 200
    assert data["result"] is None
    assert data["error"]


def test_invalid_octal_input(client):
    resp = client.post("/convert", json=_payload("89", "octal", "decimal"))
    data = resp.get_json()
    assert resp.status_code == 200
    assert data["result"] is None
    assert data["error"]


def test_invalid_hex_input(client):
    resp = client.post("/convert", json=_payload("0xz", "hexadecimal", "decimal"))
    data = resp.get_json()
    assert resp.status_code == 200
    assert data["result"] is None
    assert data["error"]


def test_invalid_decimal_input(client):
    resp = client.post("/convert", json=_payload("ten", "decimal", "binary"))
    data = resp.get_json()
    assert resp.status_code == 200
    assert data["result"] is None
    assert data["error"]


def test_invalid_text_input(client):
    resp = client.post("/convert", json=_payload("invalid", "text", "decimal"))
    data = resp.get_json()
    assert resp.status_code == 200
    assert data["result"] is None
    assert "Unable to convert text to number" in data["error"]


def test_invalid_base64_input(client):
    resp = client.post("/convert", json=_payload("!!!", "base64", "decimal"))
    data = resp.get_json()
    assert resp.status_code == 200
    assert data["result"] is None
    assert "Invalid base64 input" in data["error"]


def test_negative_to_base64_error(client):
    resp = client.post("/convert", json=_payload("-5", "decimal", "base64"))
    data = resp.get_json()
    assert resp.status_code == 200
    assert data["result"] is None
    # The service wraps exceptions with this message
    assert "Unable to convert to base64" in data["error"]

