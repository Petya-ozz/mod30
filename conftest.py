from datetime import datetime, timezone

import pytest

from .app import create_app
from .app import db as _db
from .database import Client, ClientParking, Parking


@pytest.fixture
def app():
    _app = create_app(
        {
            "TESTING": True,
            "SQLALCHEMY_DATABASE_URI": "sqlite://",
        }
    )

    with _app.app_context():
        _db.create_all()
        client = Client(
            name="ivan",
            surname="podmyshkin",
            credit_card="48240000",
            car_number="777",
        )
        parking = Parking(
            address="capucino",
            opened=True,
            count_places=100,
            count_available_places=100,
        )

        _db.session.add(parking)
        _db.session.add(client)
        _db.session.commit()

        client_parking = ClientParking(
            client_id=client.id,
            parking_id=parking.id,
            time_in=datetime(2024, 1, 1, 10, 0, tzinfo=timezone.utc),
            time_out=datetime(2024, 1, 1, 12, 0, tzinfo=timezone.utc),
        )
        _db.session.add(client_parking)
        _db.session.commit()

        yield _app
        _db.session.close()
        _db.drop_all()


@pytest.fixture
def client(app):
    client = app.test_client()
    yield client


@pytest.fixture
def db(app):
    with app.app_context():
        yield _db
