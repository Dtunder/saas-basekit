import pytest
from src.auth import register_user, login_user, validate_token
from src.database import init_db

import uuid

@pytest.fixture
def mem_db_path():
    path = f"file:memdb_{uuid.uuid4().hex}?mode=memory&cache=shared"
    init_db(path)
    return path

def test_register_success(mem_db_path):
    res = register_user("test@example.com", "password123", db_path=mem_db_path)
    assert res["success"] is True
    assert res["user_id"] is not None

def test_register_duplicate_email(mem_db_path):
    register_user("test2@example.com", "password123", db_path=mem_db_path)
    res = register_user("test2@example.com", "password456", db_path=mem_db_path)
    assert res["success"] is False
    assert "already exists" in res["error"]

def test_login_success(mem_db_path):
    register_user("login@example.com", "password123", db_path=mem_db_path)
    res = login_user("login@example.com", "password123", db_path=mem_db_path)
    assert res["success"] is True
    assert res["token"] is not None

def test_login_wrong_password(mem_db_path):
    register_user("login2@example.com", "password123", db_path=mem_db_path)
    res = login_user("login2@example.com", "wrongpass", db_path=mem_db_path)
    assert res["success"] is False
    assert "Invalid email or password" in res["error"]

def test_login_nonexistent_user(mem_db_path):
    res = login_user("nonexistent@example.com", "password123", db_path=mem_db_path)
    assert res["success"] is False
    assert "Invalid email or password" in res["error"]

def test_validate_token_success(mem_db_path):
    register_user("token@example.com", "password123", db_path=mem_db_path)
    login_res = login_user("token@example.com", "password123", db_path=mem_db_path)
    token = login_res["token"]

    val_res = validate_token(token)
    assert val_res["valid"] is True
    assert val_res["email"] == "token@example.com"

def test_validate_token_invalid(mem_db_path):
    val_res = validate_token("invalid_token_string")
    assert val_res["valid"] is False
    assert "Invalid token" in val_res["error"]

def test_register_missing_fields(mem_db_path):
    res = register_user("", "password123", db_path=mem_db_path)
    assert res["success"] is False

    res2 = register_user("test3@example.com", "", db_path=mem_db_path)
    assert res2["success"] is False
