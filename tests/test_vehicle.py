from tests.conftest import client
from datetime import datetime, timedelta
from tests.conftest import make_test_admin

def login(username):
    response = client.post(
        "/login",
        data={
            "username": username,
            "password": "123456"
        }
    )
    assert response.status_code == 200
    return {
        "Authorization": f"Bearer {response.json()['access_token']}"
    }


def register(username, admin=False):
    response = client.post(
        "/register",
        json={
            "username": username,
            "password": "123456"
        }
    )
    assert response.status_code == 200

    if admin:
        make_test_admin(username)

    return login(username)


def create_vehicle(headers, plate, active=True, available=True,
                   model="Toyota Corolla", color="White", year=2024):

    response = client.post(
        "/create_vehicle",
        json={
            "model": model,
            "color": color,
            "year": year,
            "plate_number": plate,
            "available": available,
            "active": active
        },
        headers=headers
    )

    assert response.status_code == 200
    return response.json()["id"]


def get_vehicle(headers, vehicle_id):
    response = client.get(
        f"/vehicles/{vehicle_id}",
        headers=headers
    )
    assert response.status_code == 200
    return response.json()


def test_vehicle_list_requires_auth():
    assert client.get("/vehicles").status_code == 401


def test_create_vehicle_requires_admin():
    headers = register("user_vehicle_test")

    response = client.post(
        "/create_vehicle",
        json={
            "model": "Toyota Corolla",
            "color": "White",
            "year": 2024,
            "plate_number": "ABC123",
            "available": True,
            "active": True
        },
        headers=headers
    )

    assert response.status_code == 403


def test_create_vehicle_success():
    headers = register("admin_vehicle_test", admin=True)
    create_vehicle(headers, "XYZ123")


def test_vehicle_list_authenticated_user():
    headers = register("user_list_vehicle")

    response = client.get("/vehicles", headers=headers)

    assert response.status_code == 200
    assert isinstance(response.json(), list)


def test_find_vehicle_by_id():
    headers = register("admin_find_vehicle", admin=True)

    vehicle_id = create_vehicle(
        headers,
        "TEST999",
        model="Honda Civic",
        color="Black"
    )

    body = get_vehicle(headers, vehicle_id)

    assert body["id"] == vehicle_id
    assert body["model"] == "Honda Civic"


def test_delete_vehicle_success():
    headers = register("admin_delete_vehicle", admin=True)

    vehicle_id = create_vehicle(
        headers,
        "DEL123",
        model="Mazda 3",
        color="Blue"
    )

    response = client.delete(
        f"/vehicles/{vehicle_id}",
        headers=headers
    )

    assert response.status_code == 200
    assert get_vehicle(headers, vehicle_id)["active"] is False


def test_reactivate_vehicle_success():
    headers = register("admin_reactivate", admin=True)

    vehicle_id = create_vehicle(
        headers,
        "REA123",
        model="Nissan Sentra",
        color="Gray"
    )

    assert client.delete(
        f"/vehicles/{vehicle_id}",
        headers=headers
    ).status_code == 200

    response = client.post(
        f"/vehicles/{vehicle_id}",
        headers=headers
    )

    assert response.status_code == 200
    assert get_vehicle(headers, vehicle_id)["active"] is True


def test_update_vehicle_success():
    headers = register("admin_vehicle_update49", admin=True)

    vehicle_id = create_vehicle(
        headers,
        "UPDATE49",
        active=False
    )

    response = client.put(
        f"/vehicles/{vehicle_id}",
        json={
            "model": "Toyota Camry",
            "color": "Black",
            "year": 2025,
            "available": False
        },
        headers=headers
    )

    assert response.status_code == 200

    data = get_vehicle(headers, vehicle_id)

    assert data["model"] == "Toyota Camry"
    assert data["color"] == "Black"
    assert data["year"] == 2025
    assert data["available"] is False
    assert data["active"] is False
    assert data["plate_number"] == "UPDATE49"


def test_patch_vehicle_success():
    headers = register("admin_vehicle_patch50", admin=True)

    vehicle_id = create_vehicle(
        headers,
        "PATCH50",
        model="Honda Civic"
    )

    response = client.patch(
        f"/vehicles/{vehicle_id}",
        json={"color": "Black"},
        headers=headers
    )

    assert response.status_code == 200

    data = get_vehicle(headers, vehicle_id)

    assert data["color"] == "Black"
    assert data["model"] == "Honda Civic"
    assert data["year"] == 2024
    assert data["plate_number"] == "PATCH50"
    assert data["available"] is True
    assert data["active"] is True


def test_customer_cannot_update_vehicle():
    admin = register("admin_vehicle_perm51", admin=True)
    vehicle_id = create_vehicle(admin, "PERM51")

    customer = register("customer_vehicle_perm51")

    response = client.put(
        f"/vehicles/{vehicle_id}",
        json={
            "model": "Toyota Camry",
            "color": "Black",
            "year": 2025,
            "available": False
        },
        headers=customer
    )

    assert response.status_code == 403

    data = get_vehicle(admin, vehicle_id)

    assert data["model"] == "Toyota Corolla"
    assert data["color"] == "White"
    assert data["year"] == 2024
    assert data["available"] is True
    assert data["active"] is True


def test_customer_cannot_patch_vehicle():
    admin = register("admin_vehicle_patch52", admin=True)

    vehicle_id = create_vehicle(
        admin,
        "PATCHPERM52",
        model="Honda Civic"
    )

    customer = register("customer_vehicle_patch52")

    response = client.patch(
        f"/vehicles/{vehicle_id}",
        json={"color": "Black"},
        headers=customer
    )

    assert response.status_code == 403

    data = get_vehicle(admin, vehicle_id)

    assert data["color"] == "White"
    assert data["model"] == "Honda Civic"
    assert data["active"] is True
    assert data["available"] is True


def test_customer_cannot_delete_vehicle():
    admin = register("admin_vehicle_delete53", admin=True)
    vehicle_id = create_vehicle(admin, "DELETEPERM53")

    customer = register("customer_vehicle_delete53")

    response = client.delete(
        f"/vehicles/{vehicle_id}",
        headers=customer
    )

    assert response.status_code == 403

    data = get_vehicle(admin, vehicle_id)

    assert data["active"] is True
    assert data["available"] is True


def test_customer_cannot_reactivate_vehicle():
    admin = register("admin_vehicle_reactivate54", admin=True)

    vehicle_id = create_vehicle(
        admin,
        "REACTPERM54",
        active=False,
        model="Honda Civic",
        color="Black"
    )

    customer = register("customer_vehicle_reactivate54")

    response = client.post(
        f"/vehicles/{vehicle_id}",
        headers=customer
    )

    assert response.status_code == 403

    data = get_vehicle(admin, vehicle_id)

    assert data["active"] is False
    assert data["available"] is True


def test_customer_cannot_find_inactive_vehicle():
    admin = register("admin_vehicle_inactive55", admin=True)

    vehicle_id = create_vehicle(
        admin,
        "INACTIVE55",
        active=False
    )

    customer = register("customer_vehicle_inactive55")

    response = client.get(
        f"/vehicles/{vehicle_id}",
        headers=customer
    )

    assert response.status_code == 404

    data = get_vehicle(admin, vehicle_id)

    assert data["id"] == vehicle_id
    assert data["active"] is False


def test_vehicle_list_respects_roles():
    admin = register("admin_vehicle_list56", admin=True)

    active_id = create_vehicle(admin, "ACTIVE56")

    inactive_id = create_vehicle(
        admin,
        "INACTIVE56",
        active=False,
        model="Honda Civic",
        color="Black"
    )

    customer = register("customer_vehicle_list56")

    response = client.get(
        "/vehicles?status=all",
        headers=customer
    )

    assert response.status_code == 200

    customer_ids = {
        vehicle["id"]
        for vehicle in response.json()
    }

    assert active_id in customer_ids
    assert inactive_id not in customer_ids

    assert all(
        vehicle["active"] is True
        for vehicle in response.json()
    )

    response = client.get(
        "/vehicles?status=all",
        headers=admin
    )

    assert response.status_code == 200

    admin_ids = {
        vehicle["id"]
        for vehicle in response.json()
    }

    assert active_id in admin_ids
    assert inactive_id in admin_ids


def test_admin_vehicle_status_filters():
    headers = register("admin_vehicle_status57", admin=True)

    active_id = create_vehicle(headers, "STATUS57A")

    inactive_id = create_vehicle(
        headers,
        "STATUS57B",
        active=False,
        model="Honda Civic",
        color="Black"
    )

    for status, included, excluded in (
        ("active", active_id, inactive_id),
        ("inactive", inactive_id, active_id),
    ):
        response = client.get(
            f"/vehicles?status={status}",
            headers=headers
        )

        assert response.status_code == 200

        ids = {
            vehicle["id"]
            for vehicle in response.json()
        }

        assert included in ids
        assert excluded not in ids

    response = client.get(
        "/vehicles?status=all",
        headers=headers
    )

    assert response.status_code == 200

    ids = {
        vehicle["id"]
        for vehicle in response.json()
    }

    assert active_id in ids
    assert inactive_id in ids


def test_find_vehicle_not_found():
    headers = register("customer_vehicle_not_found58")

    response = client.get(
        "/vehicles/999999",
        headers=headers
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "vehicle not found"


def test_update_vehicle_not_found():
    headers = register("admin_vehicle_not_found59", admin=True)

    response = client.put(
        "/vehicles/999999",
        json={
            "model": "Toyota Camry",
            "color": "Black",
            "year": 2025,
            "available": True
        },
        headers=headers
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "vehicle not found"


def test_patch_vehicle_not_found():
    headers = register("admin_vehicle_patch60", admin=True)

    response = client.patch(
        "/vehicles/999999",
        json={"color": "Black"},
        headers=headers
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "vehicle not found"