from tests.conftest import client, make_test_admin
from datetime import datetime, timedelta


# FUNCIONES AUXILIARES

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

    return response.json()["id"]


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


def create_admin(username):

    register(username, admin=True)

    return login(username)


def create_customer(username):

    user_id = register(username)

    return user_id, login(username)


def create_vehicle(
    headers,
    plate,
    active=True,
    available=True
):

    response = client.post(
        "/create_vehicle",
        json={
            "model": "Toyota Corolla",
            "color": "White",
            "year": 2024,
            "plate_number": plate,
            "available": available,
            "active": active
        },
        headers=headers
    )

    assert response.status_code == 200

    return response.json()["id"]


def create_rental(
    headers,
    vehicle_id,
    start_date,
    end_date
):

    return client.post(
        "/create_rental",
        json={
            "vehicle_id": vehicle_id,
            "start_date": start_date.isoformat(),
            "end_date": end_date.isoformat()
        },
        headers=headers
    )


def get_rental(headers, rental_id):

    response = client.get(
        f"/find_by_id/{rental_id}",
        headers=headers
    )

    assert response.status_code == 200

    return response.json()


def assert_dates_unchanged(
    headers,
    rental_id,
    start_date,
    end_date
):

    data = get_rental(headers, rental_id)

    assert datetime.fromisoformat(
        data["start_date"]
    ) == start_date

    assert datetime.fromisoformat(
        data["end_date"]
    ) == end_date


def prepare_rental(
    username,
    plate,
    hours=96,
    days_from_now=5
):

    headers = create_admin(username)

    vehicle_id = create_vehicle(
        headers,
        plate
    )

    start_date = (
        datetime.now()
        + timedelta(days=days_from_now)
    )

    end_date = (
        start_date
        + timedelta(hours=hours)
    )

    response = create_rental(
        headers,
        vehicle_id,
        start_date,
        end_date
    )

    assert response.status_code == 200

    return (
        headers,
        vehicle_id,
        response.json()["id"],
        start_date,
        end_date
    )


# PRUEBAS DE CREACION DE ALQUILERES

def test_create_rental_success():

    headers, vehicle_id, rental_id, start, end = (
        prepare_rental(
            "admin_rental_test",
            "REN123",
            hours=72
        )
    )

    data = get_rental(headers, rental_id)

    assert data["vehicle_id"] == vehicle_id


def test_create_rental_less_than_72_hours():

    headers = create_admin("admin_rental_72")

    vehicle_id = create_vehicle(
        headers,
        "72H123"
    )

    start = datetime.now()
    end = start + timedelta(hours=71)

    response = create_rental(
        headers,
        vehicle_id,
        start,
        end
    )

    assert response.status_code == 400


def test_create_rental_exactly_72_hours():

    headers = create_admin(
        "admin_rental_exact72"
    )

    vehicle_id = create_vehicle(
        headers,
        "EX72H"
    )

    start = datetime.now()
    end = start + timedelta(hours=72)

    response = create_rental(
        headers,
        vehicle_id,
        start,
        end
    )

    assert response.status_code == 200


def test_create_rental_overlap():

    headers = create_admin("admin_overlap")

    vehicle_id = create_vehicle(
        headers,
        "OVL123"
    )

    start = datetime.now()
    end = start + timedelta(hours=72)

    first = create_rental(
        headers,
        vehicle_id,
        start,
        end
    )

    assert first.status_code == 200

    second_start = start + timedelta(hours=24)
    second_end = second_start + timedelta(hours=72)

    second = create_rental(
        headers,
        vehicle_id,
        second_start,
        second_end
    )

    assert second.status_code == 400


def test_create_rental_inactive_vehicle():

    headers = create_admin(
        "admin_inactive_rental"
    )

    vehicle_id = create_vehicle(
        headers,
        "INA123"
    )

    delete_response = client.delete(
        f"/vehicles/{vehicle_id}",
        headers=headers
    )

    assert delete_response.status_code == 200

    start = datetime.now()
    end = start + timedelta(hours=72)

    response = create_rental(
        headers,
        vehicle_id,
        start,
        end
    )

    assert response.status_code == 400


def test_create_rental_unavailable_vehicle():

    headers = create_admin(
        "admin_unavailable_rental"
    )

    vehicle_id = create_vehicle(
        headers,
        "UNA123",
        available=False
    )

    start = datetime.now()
    end = start + timedelta(hours=72)

    response = create_rental(
        headers,
        vehicle_id,
        start,
        end
    )

    assert response.status_code == 400


# PRUEBAS DE ACTUALIZACION PUT

def test_update_rental_less_than_72_hours():

    headers, vehicle_id, rental_id, start, end = (
        prepare_rental(
            "admin_update_72",
            "UP72A",
            hours=72
        )
    )

    response = client.put(
        f"/rental_update/{rental_id}",
        json={
            "start_date": start.isoformat(),
            "end_date": (
                start + timedelta(hours=71)
            ).isoformat()
        },
        headers=headers
    )

    assert response.status_code == 400


def test_update_rental_overlap():

    headers = create_admin(
        "admin_update_overlap"
    )

    vehicle_id = create_vehicle(
        headers,
        "UPD123"
    )

    start_1 = datetime.now()
    end_1 = start_1 + timedelta(hours=72)

    first = create_rental(
        headers,
        vehicle_id,
        start_1,
        end_1
    )

    assert first.status_code == 200

    start_2 = end_1
    end_2 = start_2 + timedelta(hours=72)

    second = create_rental(
        headers,
        vehicle_id,
        start_2,
        end_2
    )

    assert second.status_code == 200

    rental_id = second.json()["id"]

    response = client.put(
        f"/rental_update/{rental_id}",
        json={
            "start_date": (
                start_1 + timedelta(hours=24)
            ).isoformat(),
            "end_date": end_2.isoformat()
        },
        headers=headers
    )

    assert response.status_code == 400


def test_update_rental_success():

    headers, vehicle_id, rental_id, start, end = (
        prepare_rental(
            "admin_put_success43",
            "PUTSUCCESS43"
        )
    )

    new_start = start + timedelta(days=1)
    new_end = new_start + timedelta(hours=120)

    response = client.put(
        f"/rental_update/{rental_id}",
        json={
            "start_date": new_start.isoformat(),
            "end_date": new_end.isoformat()
        },
        headers=headers
    )

    assert response.status_code == 200

    data = get_rental(headers, rental_id)

    assert datetime.fromisoformat(
        data["start_date"]
    ) == new_start

    assert datetime.fromisoformat(
        data["end_date"]
    ) == new_end

    assert data["vehicle_id"] == vehicle_id


def test_update_rental_other_user_forbidden():

    admin = create_admin(
        "admin_put_permissions44"
    )

    vehicle_id = create_vehicle(
        admin,
        "PUTPERM44"
    )

    owner_id, owner = create_customer(
        "owner_put44"
    )

    other_id, other = create_customer(
        "other_put44"
    )

    start = datetime.now() + timedelta(days=5)
    end = start + timedelta(hours=96)

    rental = create_rental(
        owner,
        vehicle_id,
        start,
        end
    )

    assert rental.status_code == 200

    rental_id = rental.json()["id"]

    new_start = start + timedelta(days=1)
    new_end = new_start + timedelta(hours=120)

    response = client.put(
        f"/rental_update/{rental_id}",
        json={
            "start_date": new_start.isoformat(),
            "end_date": new_end.isoformat()
        },
        headers=other
    )

    assert response.status_code == 404

    assert_dates_unchanged(
        owner,
        rental_id,
        start,
        end
    )


def test_update_rental_inactive_vehicle():

    headers, vehicle_id, rental_id, start, end = (
        prepare_rental(
            "admin_put_inactive45",
            "PUTINA45"
        )
    )

    response = client.delete(
        f"/vehicles/{vehicle_id}",
        headers=headers
    )

    assert response.status_code == 200

    new_start = start + timedelta(days=1)
    new_end = new_start + timedelta(hours=120)

    response = client.put(
        f"/rental_update/{rental_id}",
        json={
            "start_date": new_start.isoformat(),
            "end_date": new_end.isoformat()
        },
        headers=headers
    )

    assert response.status_code == 400
    assert response.json()["detail"] == (
        "vehicle inactive or unavailable"
    )

    assert_dates_unchanged(
        headers,
        rental_id,
        start,
        end
    )


def test_update_rental_unavailable_vehicle():

    headers, vehicle_id, rental_id, start, end = (
        prepare_rental(
            "admin_put_unavailable46",
            "PUTUNA46"
        )
    )

    vehicle_patch = client.patch(
        f"/vehicles/{vehicle_id}",
        json={"available": False},
        headers=headers
    )

    assert vehicle_patch.status_code == 200
    assert vehicle_patch.json()["available"] is False
    assert vehicle_patch.json()["active"] is True

    new_start = start + timedelta(days=1)
    new_end = new_start + timedelta(hours=120)

    response = client.put(
        f"/rental_update/{rental_id}",
        json={
            "start_date": new_start.isoformat(),
            "end_date": new_end.isoformat()
        },
        headers=headers
    )

    assert response.status_code == 400
    assert response.json()["detail"] == (
        "vehicle inactive or unavailable"
    )

    assert_dates_unchanged(
        headers,
        rental_id,
        start,
        end
    )


def test_update_rental_not_found():

    user_id, headers = create_customer(
        "customer_put_not_found47"
    )

    start = datetime.now() + timedelta(days=5)
    end = start + timedelta(hours=96)

    response = client.put(
        "/rental_update/999999",
        json={
            "start_date": start.isoformat(),
            "end_date": end.isoformat()
        },
        headers=headers
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "renta not found"


def test_update_rental_invalid_dates():

    headers, vehicle_id, rental_id, start, end = (
        prepare_rental(
            "admin_put_invalid48",
            "PUTINV48"
        )
    )

    invalid_start = end + timedelta(hours=24)

    response = client.put(
        f"/rental_update/{rental_id}",
        json={
            "start_date": invalid_start.isoformat(),
            "end_date": end.isoformat()
        },
        headers=headers
    )

    assert response.status_code == 400

    assert_dates_unchanged(
        headers,
        rental_id,
        start,
        end
    )


# PRUEBAS DE ELIMINACION

def test_delete_future_rental_success():

    headers, vehicle_id, rental_id, start, end = (
        prepare_rental(
            "admin_delete_future",
            "DELRENT1"
        )
    )

    response = client.delete(
        f"/rental_delete/{rental_id}",
        headers=headers
    )

    assert response.status_code == 200


def test_delete_current_rental_forbidden():

    admin = create_admin(
        "admin_delete_current"
    )

    vehicle_id = create_vehicle(
        admin,
        "CUR123"
    )

    user_id, customer = create_customer(
        "customer_delete_current"
    )

    start = datetime.now() - timedelta(hours=1)
    end = start + timedelta(hours=72)

    rental = create_rental(
        customer,
        vehicle_id,
        start,
        end
    )

    assert rental.status_code == 200

    rental_id = rental.json()["id"]

    response = client.delete(
        f"/rental_delete/{rental_id}",
        headers=customer
    )

    assert response.status_code == 403


def test_delete_historical_rental_forbidden():

    admin = create_admin(
        "admin_delete_history"
    )

    vehicle_id = create_vehicle(
        admin,
        "HIST123"
    )

    user_id, customer = create_customer(
        "customer_delete_history"
    )

    start = datetime.now() - timedelta(days=5)
    end = start + timedelta(hours=72)

    rental = create_rental(
        customer,
        vehicle_id,
        start,
        end
    )

    assert rental.status_code == 200

    rental_id = rental.json()["id"]

    response = client.delete(
        f"/rental_delete/{rental_id}",
        headers=customer
    )

    assert response.status_code == 403

    assert get_rental(customer, rental_id)["id"] == rental_id


def test_admin_delete_historical_rental_success():

    admin = create_admin(
        "admin_delete_historical"
    )

    vehicle_id = create_vehicle(
        admin,
        "ADMINHIST1"
    )

    user_id, customer = create_customer(
        "customer_admin_history"
    )

    start = datetime.now() - timedelta(days=5)
    end = start + timedelta(hours=72)

    rental = create_rental(
        customer,
        vehicle_id,
        start,
        end
    )

    assert rental.status_code == 200

    rental_id = rental.json()["id"]

    response = client.delete(
        f"/rental_delete/{rental_id}",
        headers=admin
    )

    assert response.status_code == 200

    check = client.get(
        f"/find_by_id/{rental_id}",
        headers=admin
    )

    assert check.status_code == 404


def test_customer_delete_future_rental_success():

    admin = create_admin(
        "admin_future_rental"
    )

    vehicle_id = create_vehicle(
        admin,
        "FUT123"
    )

    user_id, customer = create_customer(
        "customer_future_rental"
    )

    start = datetime.now() + timedelta(days=5)
    end = start + timedelta(hours=72)

    rental = create_rental(
        customer,
        vehicle_id,
        start,
        end
    )

    assert rental.status_code == 200

    rental_id = rental.json()["id"]

    response = client.delete(
        f"/rental_delete/{rental_id}",
        headers=customer
    )

    assert response.status_code == 200

    check = client.get(
        f"/find_by_id/{rental_id}",
        headers=customer
    )

    assert check.status_code == 404


def test_customer_cannot_delete_other_user_rental():

    admin = create_admin(
        "admin_other_rental"
    )

    vehicle_id = create_vehicle(
        admin,
        "OTHER123"
    )

    owner_id, owner = create_customer(
        "customer_owner"
    )

    other_id, other = create_customer(
        "customer_other"
    )

    start = datetime.now() + timedelta(days=5)
    end = start + timedelta(hours=72)

    rental = create_rental(
        owner,
        vehicle_id,
        start,
        end
    )

    assert rental.status_code == 200

    rental_id = rental.json()["id"]

    response = client.delete(
        f"/rental_delete/{rental_id}",
        headers=other
    )

    assert response.status_code == 404

    assert get_rental(owner, rental_id)["id"] == rental_id


# PRUEBAS DE ACTUALIZACION PATCH

def test_patch_rental_less_than_72_hours():

    headers, vehicle_id, rental_id, start, end = (
        prepare_rental(
            "admin_patch_72",
            "PATCH72"
        )
    )

    new_end = start + timedelta(hours=71)

    response = client.patch(
        f"/rental_patch/{rental_id}",
        json={
            "end_date": new_end.isoformat()
        },
        headers=headers
    )

    assert response.status_code == 400

    assert_dates_unchanged(
        headers,
        rental_id,
        start,
        end
    )


def test_patch_rental_overlap():

    headers = create_admin(
        "admin_patch_overlap"
    )

    vehicle_id = create_vehicle(
        headers,
        "PATCHOVL1"
    )

    start_1 = datetime.now() + timedelta(days=5)
    end_1 = start_1 + timedelta(hours=72)

    first = create_rental(
        headers,
        vehicle_id,
        start_1,
        end_1
    )

    assert first.status_code == 200

    start_2 = end_1
    end_2 = start_2 + timedelta(hours=72)

    second = create_rental(
        headers,
        vehicle_id,
        start_2,
        end_2
    )

    assert second.status_code == 200

    rental_id = second.json()["id"]

    new_start = start_1 + timedelta(hours=24)

    response = client.patch(
        f"/rental_patch/{rental_id}",
        json={
            "start_date": new_start.isoformat()
        },
        headers=headers
    )

    assert response.status_code == 400

    assert_dates_unchanged(
        headers,
        rental_id,
        start_2,
        end_2
    )


def test_patch_rental_success():

    headers, vehicle_id, rental_id, start, end = (
        prepare_rental(
            "admin_patch_success",
            "PATCHOK31"
        )
    )

    new_end = start + timedelta(hours=120)

    response = client.patch(
        f"/rental_patch/{rental_id}",
        json={
            "end_date": new_end.isoformat()
        },
        headers=headers
    )

    assert response.status_code == 200

    data = get_rental(headers, rental_id)

    assert datetime.fromisoformat(
        data["start_date"]
    ) == start

    assert datetime.fromisoformat(
        data["end_date"]
    ) == new_end


def test_patch_rental_other_user_forbidden():

    admin = create_admin(
        "admin_patch_permissions"
    )

    vehicle_id = create_vehicle(
        admin,
        "PATCHPERM32"
    )

    owner_id, owner = create_customer(
        "owner_patch_test"
    )

    other_id, other = create_customer(
        "other_patch_test"
    )

    start = datetime.now() + timedelta(days=5)
    end = start + timedelta(hours=96)

    rental = create_rental(
        owner,
        vehicle_id,
        start,
        end
    )

    assert rental.status_code == 200

    rental_id = rental.json()["id"]

    new_end = start + timedelta(hours=120)

    response = client.patch(
        f"/rental_patch/{rental_id}",
        json={
            "end_date": new_end.isoformat()
        },
        headers=other
    )

    assert response.status_code == 404

    assert_dates_unchanged(
        owner,
        rental_id,
        start,
        end
    )


def test_patch_rental_inactive_vehicle():

    headers, vehicle_id, rental_id, start, end = (
        prepare_rental(
            "admin_patch_inactive",
            "PATCHINA33"
        )
    )

    delete_response = client.delete(
        f"/vehicles/{vehicle_id}",
        headers=headers
    )

    assert delete_response.status_code == 200

    new_end = start + timedelta(hours=120)

    response = client.patch(
        f"/rental_patch/{rental_id}",
        json={
            "end_date": new_end.isoformat()
        },
        headers=headers
    )

    assert response.status_code == 400
    assert response.json()["detail"] == (
        "vehicle inactive or unavailable"
    )

    assert_dates_unchanged(
        headers,
        rental_id,
        start,
        end
    )


def test_patch_rental_unavailable_vehicle():

    headers, vehicle_id, rental_id, start, end = (
        prepare_rental(
            "admin_patch_unavailable",
            "PATCHUNA34"
        )
    )

    vehicle_patch = client.patch(
        f"/vehicles/{vehicle_id}",
        json={"available": False},
        headers=headers
    )

    assert vehicle_patch.status_code == 200
    assert vehicle_patch.json()["available"] is False
    assert vehicle_patch.json()["active"] is True

    new_end = start + timedelta(hours=120)

    response = client.patch(
        f"/rental_patch/{rental_id}",
        json={
            "end_date": new_end.isoformat()
        },
        headers=headers
    )

    assert response.status_code == 400
    assert response.json()["detail"] == (
        "vehicle inactive or unavailable"
    )

    assert_dates_unchanged(
        headers,
        rental_id,
        start,
        end
    )


def test_patch_rental_not_found():

    user_id, headers = create_customer(
        "customer_patch_not_found"
    )

    start = datetime.now() + timedelta(days=5)
    end = start + timedelta(hours=96)

    response = client.patch(
        "/rental_patch/999999",
        json={
            "start_date": start.isoformat(),
            "end_date": end.isoformat()
        },
        headers=headers
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "renta not found"


def test_patch_rental_invalid_dates():

    headers, vehicle_id, rental_id, start, end = (
        prepare_rental(
            "admin_patch_invalid",
            "PATCHINV36"
        )
    )

    invalid_start = end + timedelta(hours=24)

    response = client.patch(
        f"/rental_patch/{rental_id}",
        json={
            "start_date": invalid_start.isoformat()
        },
        headers=headers
    )

    assert response.status_code == 400

    assert_dates_unchanged(
        headers,
        rental_id,
        start,
        end
    )


# PRUEBAS DEL LISTADO DE ALQUILERES

def test_rental_list_only_owner():

    admin = create_admin("admin_list_owner")

    vehicle_id = create_vehicle(
        admin,
        "LISTOWNER37"
    )

    user_a_id, user_a = create_customer(
        "customer_list_a"
    )

    user_b_id, user_b = create_customer(
        "customer_list_b"
    )

    start_a = datetime.now() + timedelta(days=5)
    end_a = start_a + timedelta(hours=72)

    rental_a = create_rental(
        user_a,
        vehicle_id,
        start_a,
        end_a
    )

    assert rental_a.status_code == 200

    start_b = end_a + timedelta(days=1)
    end_b = start_b + timedelta(hours=72)

    rental_b = create_rental(
        user_b,
        vehicle_id,
        start_b,
        end_b
    )

    assert rental_b.status_code == 200

    response = client.get(
        "/list_rental?status=all",
        headers=user_a
    )

    assert response.status_code == 200

    rentals = response.json()

    assert len(rentals) == 1
    assert rentals[0]["id"] == rental_a.json()["id"]
    assert rentals[0]["user_id"] == user_a_id
    assert rentals[0]["id"] != rental_b.json()["id"]


def test_admin_rental_list_all_users():

    admin = create_admin("admin_list_all")

    vehicle_id = create_vehicle(
        admin,
        "ADMINLIST38"
    )

    user_a_id, user_a = create_customer(
        "customer_admin_list_a"
    )

    user_b_id, user_b = create_customer(
        "customer_admin_list_b"
    )

    start_a = datetime.now() + timedelta(days=5)
    end_a = start_a + timedelta(hours=72)

    rental_a = create_rental(
        user_a,
        vehicle_id,
        start_a,
        end_a
    )

    assert rental_a.status_code == 200

    start_b = end_a + timedelta(days=1)
    end_b = start_b + timedelta(hours=72)

    rental_b = create_rental(
        user_b,
        vehicle_id,
        start_b,
        end_b
    )

    assert rental_b.status_code == 200

    response = client.get(
        "/list_rental?status=all",
        headers=admin
    )

    assert response.status_code == 200

    rentals = response.json()

    rental_ids = {
        rental["id"]
        for rental in rentals
    }

    user_ids = {
        rental["user_id"]
        for rental in rentals
    }

    assert rental_a.json()["id"] in rental_ids
    assert rental_b.json()["id"] in rental_ids

    assert user_a_id in user_ids
    assert user_b_id in user_ids


def test_rental_list_status_filters():

    headers = create_admin(
        "admin_status_filters"
    )

    vehicle_id = create_vehicle(
        headers,
        "STATUS39"
    )

    now = datetime.now()

    history_start = now - timedelta(days=6)
    history_end = history_start + timedelta(hours=72)

    history = create_rental(
        headers,
        vehicle_id,
        history_start,
        history_end
    )

    assert history.status_code == 200

    current_start = now - timedelta(days=1)
    current_end = current_start + timedelta(hours=96)

    current = create_rental(
        headers,
        vehicle_id,
        current_start,
        current_end
    )

    assert current.status_code == 200

    upcoming_start = now + timedelta(days=5)
    upcoming_end = upcoming_start + timedelta(hours=72)

    upcoming = create_rental(
        headers,
        vehicle_id,
        upcoming_start,
        upcoming_end
    )

    assert upcoming.status_code == 200

    history_id = history.json()["id"]
    current_id = current.json()["id"]
    upcoming_id = upcoming.json()["id"]

    for status, expected_id in (
        ("history", history_id),
        ("current", current_id),
        ("upcoming", upcoming_id)
    ):

        response = client.get(
            f"/list_rental?status={status}",
            headers=headers
        )

        assert response.status_code == 200

        ids = {
            rental["id"]
            for rental in response.json()
        }

        assert expected_id in ids

        other_ids = {
            history_id,
            current_id,
            upcoming_id
        } - {expected_id}

        assert not ids.intersection(other_ids)

    response = client.get(
        "/list_rental?status=all",
        headers=headers
    )

    assert response.status_code == 200

    ids = {
        rental["id"]
        for rental in response.json()
    }

    assert {
        history_id,
        current_id,
        upcoming_id
    }.issubset(ids)


def test_customer_rental_list_current_only_owner():

    admin = create_admin("admin_current40")

    vehicle_a = create_vehicle(
        admin,
        "CURRENT40A"
    )

    vehicle_b = create_vehicle(
        admin,
        "CURRENT40B"
    )

    user_a_id, user_a = create_customer(
        "customer_current40_a"
    )

    user_b_id, user_b = create_customer(
        "customer_current40_b"
    )

    start = datetime.now() - timedelta(days=1)
    end = start + timedelta(hours=96)

    rental_a = create_rental(
        user_a,
        vehicle_a,
        start,
        end
    )

    rental_b = create_rental(
        user_b,
        vehicle_b,
        start,
        end
    )

    assert rental_a.status_code == 200
    assert rental_b.status_code == 200

    response = client.get(
        "/list_rental?status=current",
        headers=user_a
    )

    assert response.status_code == 200

    rentals = response.json()

    ids = {
        rental["id"]
        for rental in rentals
    }

    assert rental_a.json()["id"] in ids
    assert rental_b.json()["id"] not in ids

    assert all(
        rental["user_id"] == user_a_id
        for rental in rentals
    )


def test_customer_rental_list_history_only_owner():

    admin = create_admin("admin_history41")

    vehicle_a = create_vehicle(
        admin,
        "HISTORY41A"
    )

    vehicle_b = create_vehicle(
        admin,
        "HISTORY41B"
    )

    user_a_id, user_a = create_customer(
        "customer_history41_a"
    )

    user_b_id, user_b = create_customer(
        "customer_history41_b"
    )

    start = datetime.now() - timedelta(days=6)
    end = start + timedelta(hours=72)

    rental_a = create_rental(
        user_a,
        vehicle_a,
        start,
        end
    )

    rental_b = create_rental(
        user_b,
        vehicle_b,
        start,
        end
    )

    assert rental_a.status_code == 200
    assert rental_b.status_code == 200

    response = client.get(
        "/list_rental?status=history",
        headers=user_a
    )

    assert response.status_code == 200

    rentals = response.json()

    ids = {
        rental["id"]
        for rental in rentals
    }

    assert rental_a.json()["id"] in ids
    assert rental_b.json()["id"] not in ids

    assert all(
        rental["user_id"] == user_a_id
        for rental in rentals
    )

    assert all(
        datetime.fromisoformat(
            rental["end_date"]
        ) <= datetime.now()
        for rental in rentals
    )


def test_customer_rental_list_upcoming_only_owner():

    admin = create_admin("admin_upcoming42")

    vehicle_a = create_vehicle(
        admin,
        "UPCOMING42A"
    )

    vehicle_b = create_vehicle(
        admin,
        "UPCOMING42B"
    )

    user_a_id, user_a = create_customer(
        "customer_upcoming42_a"
    )

    user_b_id, user_b = create_customer(
        "customer_upcoming42_b"
    )

    start = datetime.now() + timedelta(days=5)
    end = start + timedelta(hours=72)

    rental_a = create_rental(
        user_a,
        vehicle_a,
        start,
        end
    )

    rental_b = create_rental(
        user_b,
        vehicle_b,
        start,
        end
    )

    assert rental_a.status_code == 200
    assert rental_b.status_code == 200

    response = client.get(
        "/list_rental?status=upcoming",
        headers=user_a
    )

    assert response.status_code == 200

    rentals = response.json()

    ids = {
        rental["id"]
        for rental in rentals
    }

    assert rental_a.json()["id"] in ids
    assert rental_b.json()["id"] not in ids

    assert all(
        rental["user_id"] == user_a_id
        for rental in rentals
    )

    assert all(
        datetime.fromisoformat(
            rental["start_date"]
        ) > datetime.now()
        for rental in rentals
    )