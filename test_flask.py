import pytest

from .database import Client, Parking


def test_add_client(client):
    client_data = {
        "name": "katya",
        "surname": "podmyshkina",
        "credit_card": "48240010",
        "car_number": "111",
    }
    resp = client.post("/clients", json=client_data)
    assert resp.status_code == 201


def test_add_parking(client):
    parking_data = {
        "address": "golovina",
        "opened": True,
        "count_places": 20,
        "count_available_places": 20,
    }
    resp = client.post("/parkings", json=parking_data)
    assert resp.status_code == 201


@pytest.mark.parking
def test_client_parking_add(client, db):
    new_client = Client(
        name="pupa",
        surname="lupa",
        credit_card="99990078",
        car_number="666",
    )
    db.session.add(new_client)
    db.session.commit()

    parking_obj = db.session.query(Parking).first()
    payload = {
        "client_id": new_client.id,
        "parking_id": parking_obj.id,
    }
    resp = client.post("/client_parkings", json=payload)
    assert resp.status_code == 201


@pytest.mark.parking
def test_client_parking_delete(client, db):
    new_client = Client(
        name="pupa",
        surname="lupa",
        credit_card="99990078",
        car_number="666",
    )
    db.session.add(new_client)
    db.session.commit()

    parking_obj = db.session.query(Parking).first()
    payload = {
        "client_id": new_client.id,
        "parking_id": parking_obj.id,
    }

    resp_in = client.post("/client_parkings", json=payload)
    assert resp_in.status_code == 201

    resp_out = client.delete("/client_parkings", json=payload)
    assert resp_out.status_code == 200


@pytest.mark.parametrize("route", ["/clients", "/clients/1"])
def test_route_status(client, route):
    resp = client.get(route)
    assert resp.status_code == 200
