from datetime import datetime

from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey
from sqlalchemy.orm import relationship

from app.database import Base


class Vehicle(Base):
    """Represents a registered vehicle in the system."""

    __tablename__ = "vehicles"

    id = Column(Integer, primary_key=True, index=True)
    registration_number = Column(String(20), unique=True, nullable=False, index=True)
    owner_name = Column(String(100), nullable=False)

    violations = relationship(
        "Violation", back_populates="vehicle", cascade="all, delete-orphan"
    )


class Officer(Base):
    """Represents a traffic enforcement officer."""

    __tablename__ = "officers"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    badge_number = Column(String(20), unique=True, nullable=False, index=True)

    violations = relationship("Violation", back_populates="officer")


class Violation(Base):
    """Represents a traffic violation issued against a vehicle.

    Statuses:
        issued   - violation raised, fine pending payment
        paid     - fine has been paid
        appealed - owner has filed an appeal
    """

    __tablename__ = "violations"

    id = Column(Integer, primary_key=True, index=True)
    vehicle_id = Column(Integer, ForeignKey("vehicles.id"), nullable=False)
    officer_id = Column(Integer, ForeignKey("officers.id"), nullable=True)
    type = Column(String(100), nullable=False)
    location = Column(String(200), nullable=False, default="")
    date = Column(DateTime, default=datetime.utcnow, nullable=False)
    fine_amount = Column(Float, nullable=False)
    status = Column(String(20), default="issued", nullable=False)

    vehicle = relationship("Vehicle", back_populates="violations")
    officer = relationship("Officer", back_populates="violations")
    payments = relationship(
        "Payment", back_populates="violation", cascade="all, delete-orphan"
    )
    appeals = relationship(
        "Appeal", back_populates="violation", cascade="all, delete-orphan"
    )


class Payment(Base):
    """Records a payment made against a violation.

    Statuses:
        pending   - payment initiated but not confirmed
        completed - payment successfully processed
        refunded  - payment was reversed
    """

    __tablename__ = "payments"

    id = Column(Integer, primary_key=True, index=True)
    violation_id = Column(Integer, ForeignKey("violations.id"), nullable=False)
    amount = Column(Float, nullable=False)
    payment_date = Column(DateTime, default=datetime.utcnow, nullable=False)
    status = Column(String(20), default="pending", nullable=False)

    violation = relationship("Violation", back_populates="payments")


class Appeal(Base):
    """Records an appeal filed against a violation.

    Statuses:
        pending  - appeal under review
        approved - appeal accepted, violation may be waived
        rejected - appeal denied, owner must pay the fine
    """

    __tablename__ = "appeals"

    id = Column(Integer, primary_key=True, index=True)
    violation_id = Column(Integer, ForeignKey("violations.id"), nullable=False)
    reason = Column(String(500), nullable=False)
    status = Column(String(20), default="pending", nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    violation = relationship("Violation", back_populates="appeals")
