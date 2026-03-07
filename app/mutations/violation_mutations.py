from datetime import datetime

import graphene
from sqlalchemy.orm import Session

from app import models
from app.types import ViolationType

# ---------------------------------------------------------------------------
# Default fine amounts per violation type (INR).
# If a fine_amount is not provided in the mutation, this table is used.
# ---------------------------------------------------------------------------
VIOLATION_FINES: dict[str, float] = {
    "over speeding": 2000.0,
    "red light": 1500.0,
    "signal jump": 1500.0,
    "no helmet": 500.0,
    "wrong parking": 800.0,
    "drunk driving": 5000.0,
    "no seatbelt": 1000.0,
    "mobile phone use": 1200.0,
    "no license": 3000.0,
    "wrong lane": 1000.0,
    "overloading": 2000.0,
    "rash driving": 2500.0,
}

VALID_VIOLATION_STATUSES = {"issued", "paid", "appealed"}


class IssueViolationInput(graphene.InputObjectType):
    vehicle_id = graphene.Int(required=True)
    officer_id = graphene.Int(description="Officer issuing the violation (optional).")
    type = graphene.String(required=True, description="Type of traffic violation.")
    location = graphene.String(description="Location where the violation occurred.")
    fine_amount = graphene.Float(
        description="Fine amount in INR. Auto-calculated from type if not provided."
    )
    date = graphene.String(
        description="ISO 8601 datetime of the incident. Defaults to current UTC time."
    )


class IssueViolation(graphene.Mutation):
    """Issue a new traffic violation against a vehicle.

    Prevents duplicate violations: the same vehicle cannot receive
    the same violation type at the same location on the same calendar day.
    """

    class Arguments:
        input = IssueViolationInput(required=True)

    violation = graphene.Field(ViolationType)
    success = graphene.Boolean()
    message = graphene.String()
    calculated_fine = graphene.Float(description="The fine amount that was applied.")

    def mutate(root, info, input):
        db: Session = info.context["request"].state.db

        # -- Validate vehicle --------------------------------------------------
        vehicle = (
            db.query(models.Vehicle)
            .filter(models.Vehicle.id == input.vehicle_id)
            .first()
        )
        if not vehicle:
            return IssueViolation(
                violation=None,
                success=False,
                message=f"Vehicle with id {input.vehicle_id} not found.",
                calculated_fine=None,
            )

        # -- Validate officer (if provided) ------------------------------------
        if input.officer_id:
            officer = (
                db.query(models.Officer)
                .filter(models.Officer.id == input.officer_id)
                .first()
            )
            if not officer:
                return IssueViolation(
                    violation=None,
                    success=False,
                    message=f"Officer with id {input.officer_id} not found.",
                    calculated_fine=None,
                )

        # -- Parse violation datetime ------------------------------------------
        violation_date = datetime.utcnow()
        if input.date:
            try:
                violation_date = datetime.fromisoformat(input.date)
            except ValueError:
                return IssueViolation(
                    violation=None,
                    success=False,
                    message="Invalid date format. Use ISO 8601: YYYY-MM-DDTHH:MM:SS",
                    calculated_fine=None,
                )

        location = input.location or ""

        # -- Duplicate violation check -----------------------------------------
        # Same vehicle + same type + same location on the same calendar day.
        violation_day = violation_date.date()
        existing_today = (
            db.query(models.Violation)
            .filter(
                models.Violation.vehicle_id == input.vehicle_id,
                models.Violation.type == input.type,
                models.Violation.location == location,
            )
            .all()
        )
        for v in existing_today:
            if v.date.date() == violation_day:
                return IssueViolation(
                    violation=None,
                    success=False,
                    message=(
                        f"Duplicate violation detected. Vehicle {input.vehicle_id} already has "
                        f"a '{input.type}' violation at '{location}' on {violation_day}."
                    ),
                    calculated_fine=None,
                )

        # -- Fine calculation --------------------------------------------------
        fine_amount = input.fine_amount
        if not fine_amount or fine_amount <= 0:
            fine_amount = VIOLATION_FINES.get(input.type.lower().strip(), 1000.0)

        # -- Create the violation ----------------------------------------------
        violation = models.Violation(
            vehicle_id=input.vehicle_id,
            officer_id=input.officer_id,
            type=input.type,
            location=location,
            date=violation_date,
            fine_amount=fine_amount,
            status="issued",
        )
        db.add(violation)
        db.commit()
        db.refresh(violation)

        return IssueViolation(
            violation=violation,
            success=True,
            message=(
                f"Violation '{input.type}' issued to vehicle {input.vehicle_id}. "
                f"Fine: INR {fine_amount}."
            ),
            calculated_fine=fine_amount,
        )


class UpdateViolationStatus(graphene.Mutation):
    """Manually update the status of a violation.

    Valid transitions: issued -> paid | appealed, appealed -> issued (after appeal resolved).
    """

    class Arguments:
        id = graphene.Int(required=True)
        status = graphene.String(required=True)

    violation = graphene.Field(ViolationType)
    success = graphene.Boolean()
    message = graphene.String()

    def mutate(root, info, id, status):
        db: Session = info.context["request"].state.db

        if status not in VALID_VIOLATION_STATUSES:
            return UpdateViolationStatus(
                violation=None,
                success=False,
                message=f"Invalid status '{status}'. Must be one of: {', '.join(VALID_VIOLATION_STATUSES)}.",
            )

        violation = (
            db.query(models.Violation).filter(models.Violation.id == id).first()
        )
        if not violation:
            return UpdateViolationStatus(
                violation=None, success=False, message="Violation not found."
            )

        old_status = violation.status
        violation.status = status
        db.commit()
        db.refresh(violation)

        return UpdateViolationStatus(
            violation=violation,
            success=True,
            message=f"Violation status changed from '{old_status}' to '{status}'.",
        )


class AssignOfficerToViolation(graphene.Mutation):
    """Link a specific officer to an existing violation."""

    class Arguments:
        violation_id = graphene.Int(required=True)
        officer_id = graphene.Int(required=True)

    violation = graphene.Field(ViolationType)
    success = graphene.Boolean()
    message = graphene.String()

    def mutate(root, info, violation_id, officer_id):
        db: Session = info.context["request"].state.db

        violation = (
            db.query(models.Violation)
            .filter(models.Violation.id == violation_id)
            .first()
        )
        if not violation:
            return AssignOfficerToViolation(
                violation=None, success=False, message="Violation not found."
            )

        officer = (
            db.query(models.Officer).filter(models.Officer.id == officer_id).first()
        )
        if not officer:
            return AssignOfficerToViolation(
                violation=None, success=False, message="Officer not found."
            )

        violation.officer_id = officer_id
        db.commit()
        db.refresh(violation)

        return AssignOfficerToViolation(
            violation=violation,
            success=True,
            message=f"Officer '{officer.name}' ({officer.badge_number}) assigned to violation {violation_id}.",
        )


class ViolationMutations:
    issue_violation = IssueViolation.Field()
    update_violation_status = UpdateViolationStatus.Field()
    assign_officer_to_violation = AssignOfficerToViolation.Field()
