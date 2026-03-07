import graphene

from app.mutations.vehicle_mutations import VehicleMutations
from app.mutations.officer_mutations import OfficerMutations
from app.mutations.violation_mutations import ViolationMutations
from app.mutations.payment_mutations import PaymentMutations
from app.mutations.appeal_mutations import AppealMutations


class Mutation(
    VehicleMutations,
    OfficerMutations,
    ViolationMutations,
    PaymentMutations,
    AppealMutations,
    graphene.ObjectType,
):
    """Root Mutation type.

    Combines all domain mutations:
    - VehicleMutations  : createVehicle, updateVehicle, deleteVehicle
    - OfficerMutations  : createOfficer, updateOfficer, deleteOfficer
    - ViolationMutations: issueViolation, updateViolationStatus, assignOfficerToViolation
    - PaymentMutations  : makePayment, updatePaymentStatus
    - AppealMutations   : fileAppeal, processAppeal
    """
