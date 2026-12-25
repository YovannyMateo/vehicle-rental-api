from tests.conftest import client


def test_register_user():

    response = client.post(
        "/register",
        json={
            "username": "usuario_test_995",
            "password": "123456"
        }
    )

    assert response.status_code == 200


def test_login_success():

    # Registrar usuario para este test
    register_response = client.post(
        "/register",
        json={
            "username": "usuario_login_success",
            "password": "123456"
        }
    )

    assert register_response.status_code == 200

    # Iniciar sesión con el usuario creado
    response = client.post(
        "/login",
        data={
            "username": "usuario_login_success",
            "password": "123456"
        }
    )

    assert response.status_code == 200

    body = response.json()

    assert "access_token" in body
    assert body["token_type"] == "bearer"
    
    
def test_register_duplicate_user():

    client.post(
        "/register",
        json={
            "username": "usuario_repetido",
            "password": "123456"
        }
    )

    response = client.post(
        "/register",
        json={
            "username": "usuario_repetido",
            "password": "123456"
        }
    )

    assert response.status_code == 400
    
    
def test_login_wrong_password():

    client.post(
        "/register",
        json={
            "username": "usuario_wrong_password",
            "password": "123456"
        }
    )

    response = client.post(
        "/login",
        data={
            "username": "usuario_wrong_password",
            "password": "999999"
        }
    )

    assert response.status_code == 401
    
    
    
def test_login_user_not_found():

    response = client.post(
        "/login",
        data={
            "username": "usuario_que_no_existe",
            "password": "123456"
        }
    )

    assert response.status_code == 401
    
def test_invalid_token():

    # Intentar acceder con un token inventado
    response = client.get(
        "/vehicles",
        headers={
            "Authorization": "Bearer token_invalido_123456"
        }
    )

    assert response.status_code == 401
    
def test_expired_token():

    from datetime import datetime, timedelta, timezone
    from jose import jwt
    from app.auth import SECRET_KEY, ALGORITHM

    # Crear token expirado
    payload = {
        "sub": "usuario_expirado",
        "role": "customer",
        "exp": datetime.now(timezone.utc) - timedelta(hours=1)
    }

    expired_token = jwt.encode(
        payload,
        SECRET_KEY,
        algorithm=ALGORITHM
    )

    # Intentar acceder a endpoint protegido
    response = client.get(
        "/vehicles",
        headers={
            "Authorization": f"Bearer {expired_token}"
        }
    )

    assert response.status_code == 401
    
def test_register_does_not_expose_password():

    # Registrar usuario
    response = client.post(
        "/register",
        json={
            "username": "customer_secure_register63",
            "password": "123456"
        }
    )

    assert response.status_code == 200

    # Obtener respuesta
    body = response.json()

    # Comprobar campos permitidos
    assert "id" in body
    assert body["username"] == "customer_secure_register63"
    assert body["role"] == "customer"

    # Comprobar que no se expone información sensible
    assert "password" not in body
    assert "hashed_password" not in body
    assert "access_token" not in body

    # Comprobar que la contraseña no aparece en la respuesta
    assert "123456" not in response.text
    assert "$2b$" not in response.text