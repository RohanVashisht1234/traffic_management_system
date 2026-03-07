import graphene
from sqlalchemy.orm import Session

from app import models
from app.types import VehicleType


class CreateVehicleInput(graphene.InputObjectType):
    registration_number = graphene.String(required=True)
    owner_name = graphene.String(required=True)


class UpdateVehicleInput(graphene.InputObjectType):
    registration_number = graphene.String()
    owner_name = graphene.String()


class CreateVehicle(graphene.Mutation):
    """Register a new vehicle in the system."""

    class Arguments:
        input = CreateVehicleInput(required=True)

    vehicle = graphene.Field(VehicleType)
    success = graphene.Boolean()
    message = graphene.String()

    def mutate(root, info, input):
        db: Session = info.context["request"].state.db

        existing = (
            db.query(models.Vehicle)
            .filter(models.Vehicle.registration_number == input.registration_number)
            .first()
        )
        if existing:
            return CreateVehicle(
                vehicle=None,
                success=False,
                message=f"Vehicle with registration '{input.registration_number}' already exists.",
            )

        vehicle = models.Vehicle(
            registration_number=input.registration_number,
            owner_name=input.owner_name,
        )
        db.add(vehicle)
        db.commit()
        db.refresh(vehicle)

        return CreateVehicle(
            vehicle=vehicle,
            success=True,
            message="Vehicle registered successfully.",
        )


class UpdateVehicle(graphene.Mutation):
    """Update an existing vehicle's details."""

    class Arguments:
        id = graphene.Int(required=True)
        input = UpdateVehicleInput(required=True)

    vehicle = graphene.Field(VehicleType)
    success = graphene.Boolean()
    message = graphene.String()

    def mutate(root, info, id, input):
        db: Session = info.context["request"].state.db

        vehicle = db.query(models.Vehicle).filter(models.Vehicle.id == id).first()
        if not vehicle:
            return UpdateVehicle(vehicle=None, success=False, message="Vehicle not found.")

        if input.registration_number is not None:
            # Check uniqueness before updating
            conflict = (
                db.query(models.Vehicle)
                .filter(
                    models.Vehicle.registration_number == input.registration_number,
                    models.Vehicle.id != id,
                )
                .first()
            )
            if conflict:
                return UpdateVehicle(
                    vehicle=None,
                    success=False,
                    message=f"Registration number '{input.registration_number}' is already in use.",
                )
            vehicle.registration_number = input.registration_number

        if input.owner_name is not None:
            vehicle.owner_name = input.owner_name

        db.commit()
        db.refresh(vehicle)

        return UpdateVehicle(
            vehicle=vehicle, success=True, message="Vehicle updated successfully."
        )


class DeleteVehicle(graphene.Mutation):
    """Remove a vehicle and all associated violations from the system."""

    class Arguments:
        id = graphene.Int(required=True)

    success = graphene.Boolean()
    message = graphene.String()

    def mutate(root, info, id):
        db: Session = info.context["request"].state.db

        vehicle = db.query(models.Vehicle).filter(models.Vehicle.id == id).first()
        if not vehicle:
            return DeleteVehicle(success=False, message="Vehicle not found.")

        db.delete(vehicle)
        db.commit()

        return DeleteVehicle(success=True, message=f"Vehicle '{vehicle.registration_number}' deleted.")


class VehicleMutations:
    create_vehicle = CreateVehicle.Field()
    update_vehicle = UpdateVehicle.Field()
    delete_vehicle = DeleteVehicle.Field()
