from app.core.security import (
    create_access_token,
    decode_token,
    hash_password,
    verify_password,
)


def test_hash_password_roundtrip():
    hashed = hash_password("123456")
    assert verify_password("123456", hashed)
    assert not verify_password("wrong", hashed)


def test_jwt_roundtrip():
    token = create_access_token(42)
    assert decode_token(token) == 42
    assert decode_token("invalid.token.here") is None
