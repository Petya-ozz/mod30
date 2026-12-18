from .factories import ClientFactory, ParkingFactory


def test_add_client(client):
    c = ClientFactory.build()
    payload = {
        'name': c.name,
        'surname': c.surname,
        'credit_card': c.credit_card,
        'car_number': c.car_number,
    }
    resp = client.post('/clients', json=payload)
    assert resp.status_code == 201


def test_add_parking(client):
    p = ParkingFactory.build()         #
    payload = {
        'address': p.address,
        'opened': p.opened,
        'count_places': p.count_places,
    }
    resp = client.post('/parkings', json=payload)
    assert resp.status_code == 201