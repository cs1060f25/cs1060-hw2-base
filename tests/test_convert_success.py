import base64
from num2words import num2words


def _b64_from_int_little(n: int) -> str:
    if n < 0:
        raise ValueError("negative not supported for base64 here")
    byte_len = (n.bit_length() + 7) // 8
    b = n.to_bytes(byte_len, byteorder="little")
    return base64.b64encode(b).decode("utf-8")


def _payload(input_value, input_type, output_type):
    return {"input": input_value, "inputType": input_type, "outputType": output_type}


def test_index_route_ok(client):
    resp = client.get("/")
    assert resp.status_code == 200


def test_text_input_all_outputs_for_ten(client):
    # Choose 10 because text_to_number supports up to ten
    n = 10
    expected = {
        "text": num2words(n),
        "binary": bin(n)[2:],
        "octal": oct(n)[2:],
        "decimal": str(n),
        "hexadecimal": hex(n)[2:],
        # Little-endian base64 as specified in the assignment
        "base64": _b64_from_int_little(n),
    }

    for output_type, exp_val in expected.items():
        resp = client.post("/convert", json=_payload("Ten!!", "text", output_type))
        data = resp.get_json()
        assert resp.status_code == 200
        assert data["error"] is None
        assert data["result"] == exp_val


def test_numeric_inputs_all_outputs_for_ten(client):
    # Verify cross conversions from each numeric/base64 input type
    n = 10
    inputs = {
        "binary": bin(n)[2:],
        "octal": oct(n)[2:],
        "decimal": str(n),
        "hexadecimal": hex(n)[2:],
        # Base64 little-endian representation
        "base64": _b64_from_int_little(n),
    }

    expected = {
        "text": num2words(n),
        "binary": bin(n)[2:],
        "octal": oct(n)[2:],
        "decimal": str(n),
        "hexadecimal": hex(n)[2:],
        "base64": _b64_from_int_little(n),
    }

    for in_type, in_val in inputs.items():
        for out_type, exp_val in expected.items():
            resp = client.post("/convert", json=_payload(in_val, in_type, out_type))
            data = resp.get_json()
            assert resp.status_code == 200
            assert data["error"] is None
            assert data["result"] == exp_val


def test_base64_endianness_examples(client):
    # Use a multi-byte value where endian matters: 513 (0x0201)
    n = 513
    b64_le = _b64_from_int_little(n)  # expected little-endian

    # 1) base64 -> decimal (using little-endian expectation per assignment)
    resp = client.post("/convert", json=_payload(b64_le, "base64", "decimal"))
    data = resp.get_json()
    assert resp.status_code == 200
    assert data["error"] is None
    assert data["result"] == str(n)

    # 2) decimal -> base64 (little-endian expectation)
    resp = client.post("/convert", json=_payload(str(n), "decimal", "base64"))
    data = resp.get_json()
    assert resp.status_code == 200
    assert data["error"] is None
    assert data["result"] == b64_le

