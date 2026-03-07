"""
Seed script - populates the database with sample data for development and testing.

Usage:
    uv run python seed.py

The script clears all existing data before inserting fresh records.
"""

import sys
import os
from datetime import datetime, timedelta

# Ensure the project root is on the path when run directly.
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app import models  # noqa: F401 - registers models with Base
from app.database import SessionLocal, init_db


def clear_tables(db) -> None:
    """Delete all rows in dependency order."""
    db.query(models.Appeal).delete()
    db.query(models.Payment).delete()
    db.query(models.Violation).delete()
    db.query(models.Officer).delete()
    db.query(models.Vehicle).delete()
    db.commit()
    print("Cleared existing data.")


def seed_vehicles(db) -> list[models.Vehicle]:
    vehicles = [
        models.Vehicle(registration_number="MH01AB1234", owner_name="Rajesh Kumar"),
        models.Vehicle(registration_number="MH02CD5678", owner_name="Priya Sharma"),
        models.Vehicle(registration_number="DL03EF9012", owner_name="Amit Patel"),
        models.Vehicle(registration_number="KA04GH3456", owner_name="Sunita Reddy"),
        models.Vehicle(registration_number="TN05IJ7890", owner_name="Vikram Singh"),
        models.Vehicle(registration_number="GJ06KL2345", owner_name="Hetal Desai"),
    ]
    db.add_all(vehicles)
    db.commit()
    print(f"Seeded {len(vehicles)} vehicles.")
    return vehicles


def seed_officers(db) -> list[models.Officer]:
    officers = [
        models.Officer(name="Inspector Ramesh Patil",      badge_number="MH-1001"),
        models.Officer(name="Sub-Inspector Kavitha Nair",  badge_number="MH-1002"),
        models.Officer(name="Constable Deepak Joshi",      badge_number="DL-2001"),
        models.Officer(name="Sergeant Anand Verma",        badge_number="KA-3001"),
    ]
    db.add_all(officers)
    db.commit()
    print(f"Seeded {len(officers)} officers.")
    return officers


def seed_violations(
    db,
    vehicles: list[models.Vehicle],
    officers: list[models.Officer],
) -> list[models.Violation]:
    now = datetime.utcnow()

    violations = [
        # Issued - awaiting payment
        models.Violation(
            vehicle_id=vehicles[0].id,
            officer_id=officers[0].id,
            type="Over Speeding",
            location="Highway NH-48, Km 23",
            date=now - timedelta(days=10),
            fine_amount=2000.0,
            status="issued",
        ),
        # Paid
        models.Violation(
            vehicle_id=vehicles[1].id,
            officer_id=officers[1].id,
            type="Red Light",
            location="MG Road Junction, Pune",
            date=now - timedelta(days=7),
            fine_amount=1500.0,
            status="paid",
        ),
        # Under appeal
        models.Violation(
            vehicle_id=vehicles[2].id,
            officer_id=officers[0].id,
            type="No Helmet",
            location="Ring Road, Delhi",
            date=now - timedelta(days=5),
            fine_amount=500.0,
            status="appealed",
        ),
        # Issued
        models.Violation(
            vehicle_id=vehicles[3].id,
            officer_id=officers[2].id,
            type="Wrong Parking",
            location="Commercial Street, Bangalore",
            date=now - timedelta(days=3),
            fine_amount=800.0,
            status="issued",
        ),
        # Issued - same vehicle as violations[0] but different type/location
        models.Violation(
            vehicle_id=vehicles[0].id,
            officer_id=officers[1].id,
            type="Mobile Phone Use",
            location="Andheri West, Mumbai",
            date=now - timedelta(days=1),
            fine_amount=1200.0,
            status="issued",
        ),
        # Issued - serious offence
        models.Violation(
            vehicle_id=vehicles[4].id,
            officer_id=officers[0].id,
            type="Drunk Driving",
            location="Chennai Bypass Road",
            date=now - timedelta(days=2),
            fine_amount=5000.0,
            status="issued",
        ),
        # Issued
        models.Violation(
            vehicle_id=vehicles[5].id,
            officer_id=officers[3].id,
            type="Signal Jump",
            location="SG Highway, Ahmedabad",
            date=now - timedelta(days=4),
            fine_amount=1500.0,
            status="issued",
        ),
        # Issued - no license
        models.Violation(
            vehicle_id=vehicles[2].id,
            officer_id=officers[2].id,
            type="No License",
            location="Connaught Place, Delhi",
            date=now - timedelta(days=6),
            fine_amount=3000.0,
            status="issued",
        ),
    ]
    db.add_all(violations)
    db.commit()
    print(f"Seeded {len(violations)} violations.")
    return violations


def seed_payments(
    db,
    violations: list[models.Violation],
) -> list[models.Payment]:
    now = datetime.utcnow()

    # Payment for the 'paid' violation (index 1)
    payments = [
        models.Payment(
            violation_id=violations[1].id,
            amount=1500.0,
            payment_date=now - timedelta(days=6),
            status="completed",
        ),
    ]
    db.add_all(payments)
    db.commit()
    print(f"Seeded {len(payments)} payments.")
    return payments


def seed_appeals(
    db,
    violations: list[models.Violation],
) -> list[models.Appeal]:
    now = datetime.utcnow()

    # Appeal for the 'appealed' violation (index 2)
    appeals = [
        models.Appeal(
            violation_id=violations[2].id,
            reason=(
                "I was wearing a helmet at the time of the incident. "
                "The officer may have been mistaken about my vehicle. "
                "I have CCTV footage from a nearby shop as supporting evidence."
            ),
            status="pending",
            created_at=now - timedelta(days=4),
        ),
    ]
    db.add_all(appeals)
    db.commit()
    print(f"Seeded {len(appeals)} appeals.")
    return appeals


def seed() -> None:
    print("Initializing database schema...")
    init_db()

    db = SessionLocal()
    try:
        clear_tables(db)

        vehicles  = seed_vehicles(db)
        officers  = seed_officers(db)
        violations = seed_violations(db, vehicles, officers)
        payments  = seed_payments(db, violations)
        appeals   = seed_appeals(db, violations)

        print()
        print("Database seeded successfully!")
        print()
        print("Summary")
        print("-------")
        print(f"  Vehicles   : {len(vehicles)}")
        print(f"  Officers   : {len(officers)}")
        print(f"  Violations : {len(violations)}")
        print(f"  Payments   : {len(payments)}")
        print(f"  Appeals    : {len(appeals)}")
        print()
        print("Vehicle IDs  :", [v.id for v in vehicles])
        print("Officer IDs  :", [o.id for o in officers])
        print("Violation IDs:", [v.id for v in violations])

    except Exception as exc:
        db.rollback()
        print(f"ERROR: {exc}")
        raise
    finally:
        db.close()


if __name__ == "__main__":
    seed()
