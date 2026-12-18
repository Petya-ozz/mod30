from sqlalchemy.orm import DeclarativeBase, mapped_column, Mapped
from sqlalchemy import String, Boolean, Integer, ForeignKey, DateTime, UniqueConstraint
from typing import Optional
from datetime import datetime

class Base(DeclarativeBase):
    pass


class Client(Base):
    __tablename__ = 'client'

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(50))
    surname: Mapped[str] = mapped_column(String(50))
    credit_card: Mapped[Optional[str]] = mapped_column(String(50))
    car_number: Mapped[Optional[str]] = mapped_column(String(10))


class Parking(Base):
    __tablename__ = 'parking'

    id: Mapped[int] = mapped_column(primary_key=True)
    address: Mapped[str] = mapped_column(String(100))
    opened: Mapped[Optional[bool]] = mapped_column(Boolean)
    count_places: Mapped[int] = mapped_column()
    count_available_places: Mapped[int] = mapped_column()


class ClientParking(Base):
    __tablename__ = 'client_parking'
    __table_args__ = (
        UniqueConstraint('parking_id', 'client_id', name='unique_client_parking_id'),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    client_id: Mapped[Optional[int]] = mapped_column(ForeignKey('client.id'))
    parking_id: Mapped[Optional[int]] = mapped_column(ForeignKey('parking.id'))
    time_in: Mapped[Optional[datetime]] = mapped_column(DateTime)
    time_out: Mapped[Optional[datetime]] = mapped_column(DateTime)

