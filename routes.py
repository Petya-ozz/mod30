from datetime import datetime, timezone

from flask import Blueprint, request

from .app import db
from .database import Client, ClientParking, Parking

bp = Blueprint("routes", __name__)


@bp.route("/clients", methods=["GET"])
def clients():
    result = db.session.query(Client).all()
    return [
        {
            "id": c.id,
            "name": c.name,
            "surname": c.surname,
            "credit_card": c.credit_card,
            "car_number": c.car_number,
        }
        for c in result
    ], 200


@bp.route("/clients/<int:client_id>", methods=["GET"])
def get_client_id(client_id):
    result = db.session.query(Client).filter_by(id=client_id).first()
    if result is None:
        return {"message": "Client not found"}, 404
    return {
        "id": result.id,
        "name": result.name,
        "surname": result.surname,
        "credit_card": result.credit_card,
        "car_number": result.car_number,
    }, 200


@bp.route("/clients", methods=["POST"])
def add_client():
    data = request.get_json(silent=True)
    if data is None:
        return {"message": "No data provided"}, 400

    if not data.get("name") or not data.get("surname"):
        return {"message": "name and surname are required"}, 400
    client = Client(
        name=data["name"],
        surname=data["surname"],
        credit_card=data.get("credit_card"),
        car_number=data.get("car_number"),
    )
    try:
        db.session.add(client)
        db.session.commit()
    except Exception:
        db.session.rollback()
        return {"message": "failed to create client"}, 400

    return {"message": "Client created"}, 201


@bp.route("/parkings", methods=["POST"])
def add_parking():
    data = request.get_json(silent=True)
    if data is None:
        return {"message": "No data provided"}, 400

    if not data.get("address") or not data.get("count_places"):
        return {"message": "address ,count_places are required"}, 400
    parking = Parking(
        address=data["address"],
        opened=data.get("opened"),
        count_places=data["count_places"],
        count_available_places=data["count_places"],
    )
    try:
        db.session.add(parking)
        db.session.commit()
    except Exception:
        db.session.rollback()
        return {"message": "failed to create parking"}, 400

    return {"message": "Parking created"}, 201


@bp.route("/client_parkings", methods=["POST"])
def add_client_parking():
    data = request.get_json(silent=True)
    if not data:
        return {"message": "invalid or empty JSON"}, 400

    if not data.get("client_id") or not data.get("parking_id"):
        return {"message": "client_id and parking_id are required"}, 400

    client_id, parking_id = data["client_id"], data["parking_id"]

    client = db.session.query(Client).filter_by(id=client_id).first()
    if client is None:
        return {"message": "Client not found"}, 404

    parking = db.session.query(Parking).filter_by(id=parking_id).first()
    if parking is None:
        return {"message": "Parking not found"}, 404

    if not parking.opened or parking.count_available_places < 1:
        return {"message": "Parking is closed or no available places"}, 400

    client_parking = ClientParking(
        client_id=client_id,
        parking_id=parking_id,
        time_in=datetime.now(timezone.utc),
    )
    try:
        db.session.add(client_parking)
        parking.count_available_places -= 1
        db.session.commit()
    except Exception:
        db.session.rollback()
        return {"message": "failed to create client_parking"}, 400

    return {"message": "Client parking created"}, 201


@bp.route("/client_parkings", methods=["DELETE"])
def delete_client_parking():
    data = request.get_json(silent=True)
    if not data:
        return {"message": "invalid or empty JSON"}, 400

    if not data.get("client_id") or not data.get("parking_id"):
        return {"message": "client_id and parking_id are required"}, 400

    client_id, parking_id = data["client_id"], data["parking_id"]

    client = db.session.query(Client).filter_by(id=client_id).first()
    if client is None:
        return {"message": "Client not found"}, 404

    parking = db.session.query(Parking).filter_by(id=parking_id).first()
    if parking is None:
        return {"message": "Parking not found"}, 404

    if not client.credit_card:
        return {"message": "Client has no credit card"}, 400

    client_parking = (
        db.session.query(ClientParking)
        .filter_by(
            client_id=client_id,
            parking_id=parking_id,
            time_out=None,
        )
        .first()
    )
    if client_parking is None:
        return {"message": "Active parking session not found"}, 404

    time_in = client_parking.time_in
    if time_in.tzinfo is None:
        time_in = time_in.replace(tzinfo=timezone.utc)
    parking_time = datetime.now(timezone.utc) - time_in

    try:
        client_parking.time_out = datetime.now(timezone.utc)
        parking.count_available_places += 1
        db.session.commit()
    except Exception:
        db.session.rollback()
        return {"message": "failed to close client_parking"}, 400

    return ({"message": f"Client parking closed. Time parked: {parking_time}"}, 200)
