import graphene
from sqlalchemy.orm import Session

from app import models
from app.types import OfficerType


class CreateOfficerInput(graphene.InputObjectType):
    name = graphene.String(required=True)
    badge_number = graphene.String(required=True)


class UpdateOfficerInput(graphene.InputObjectType):
    name = graphene.String()
    badge_number = graphene.String()


class CreateOfficer(graphene.Mutation):
    """Register a new traffic enforcement officer."""

    class Arguments:
        input = CreateOfficerInput(required=True)

    officer = graphene.Field(OfficerType)
    success = graphene.Boolean()
    message = graphene.String()

    def mutate(root, info, input):
        db: Session = info.context["request"].state.db

        existing = (
            db.query(models.Officer)
            .filter(models.Officer.badge_number == input.badge_number)
            .first()
        )
        if existing:
            return CreateOfficer(
                officer=None,
                success=False,
                message=f"Officer with badge number '{input.badge_number}' already exists.",
            )

        officer = models.Officer(
            name=input.name,
            badge_number=input.badge_number,
        )
        db.add(officer)
        db.commit()
        db.refresh(officer)

        return CreateOfficer(
            officer=officer, success=True, message="Officer registered successfully."
        )


class UpdateOfficer(graphene.Mutation):
    """Update an existing officer's details."""

    class Arguments:
        id = graphene.Int(required=True)
        input = UpdateOfficerInput(required=True)

    officer = graphene.Field(OfficerType)
    success = graphene.Boolean()
    message = graphene.String()

    def mutate(root, info, id, input):
        db: Session = info.context["request"].state.db

        officer = db.query(models.Officer).filter(models.Officer.id == id).first()
        if not officer:
            return UpdateOfficer(officer=None, success=False, message="Officer not found.")

        if input.badge_number is not None:
            conflict = (
                db.query(models.Officer)
                .filter(
                    models.Officer.badge_number == input.badge_number,
                    models.Officer.id != id,
                )
                .first()
            )
            if conflict:
                return UpdateOfficer(
                    officer=None,
                    success=False,
                    message=f"Badge number '{input.badge_number}' is already in use.",
                )
            officer.badge_number = input.badge_number

        if input.name is not None:
            officer.name = input.name

        db.commit()
        db.refresh(officer)

        return UpdateOfficer(
            officer=officer, success=True, message="Officer updated successfully."
        )


class DeleteOfficer(graphene.Mutation):
    """Remove an officer from the system."""

    class Arguments:
        id = graphene.Int(required=True)

    success = graphene.Boolean()
    message = graphene.String()

    def mutate(root, info, id):
        db: Session = info.context["request"].state.db

        officer = db.query(models.Officer).filter(models.Officer.id == id).first()
        if not officer:
            return DeleteOfficer(success=False, message="Officer not found.")

        db.delete(officer)
        db.commit()

        return DeleteOfficer(
            success=True, message=f"Officer '{officer.name}' ({officer.badge_number}) deleted."
        )


class OfficerMutations:
    create_officer = CreateOfficer.Field()
    update_officer = UpdateOfficer.Field()
    delete_officer = DeleteOfficer.Field()
