import graphene
from sqlalchemy.orm import Session

from app import models
from app.types import PaymentType

VALID_PAYMENT_STATUSES = {"pending", "completed", "refunded"}


class MakePaymentInput(graphene.InputObjectType):
    violation_id = graphene.Int(required=True)
    amount = graphene.Float(required=True, description="Payment amount in INR.")


class MakePayment(graphene.Mutation):
    """Submit a fine payment for a violation.

    Rules:
    - Violation must be in 'issued' status (not already paid or under appeal).
    - Payment amount must be >= the fine amount.
    - On success, violation status is automatically updated to 'paid'.
    - Payment history is preserved (multiple payment records can exist per violation).
    """

    class Arguments:
        input = MakePaymentInput(required=True)

    payment = graphene.Field(PaymentType)
    success = graphene.Boolean()
    message = graphene.String()

    def mutate(root, info, input):
        db: Session = info.context["request"].state.db

        violation = (
            db.query(models.Violation)
            .filter(models.Violation.id == input.violation_id)
            .first()
        )
        if not violation:
            return MakePayment(
                payment=None, success=False, message="Violation not found."
            )

        if violation.status == "paid":
            return MakePayment(
                payment=None,
                success=False,
                message="This violation has already been paid in full.",
            )

        if violation.status == "appealed":
            return MakePayment(
                payment=None,
                success=False,
                message="Payment is blocked while this violation is under appeal. Await appeal resolution.",
            )

        if input.amount < violation.fine_amount:
            return MakePayment(
                payment=None,
                success=False,
                message=(
                    f"Payment amount INR {input.amount} is less than the required fine "
                    f"INR {violation.fine_amount}. Full payment is required."
                ),
            )

        # Record the payment
        payment = models.Payment(
            violation_id=input.violation_id,
            amount=input.amount,
            status="completed",
        )
        db.add(payment)

        # Mark the violation as paid
        violation.status = "paid"

        db.commit()
        db.refresh(payment)

        return MakePayment(
            payment=payment,
            success=True,
            message=f"Payment of INR {input.amount} completed. Violation #{input.violation_id} is now marked as paid.",
        )


class UpdatePaymentStatus(graphene.Mutation):
    """Update the status of an existing payment.

    Setting status to 'refunded' resets the associated violation to 'issued'
    so the owner can pay again or file an appeal.
    """

    class Arguments:
        id = graphene.Int(required=True)
        status = graphene.String(required=True)

    payment = graphene.Field(PaymentType)
    success = graphene.Boolean()
    message = graphene.String()

    def mutate(root, info, id, status):
        db: Session = info.context["request"].state.db

        if status not in VALID_PAYMENT_STATUSES:
            return UpdatePaymentStatus(
                payment=None,
                success=False,
                message=f"Invalid status '{status}'. Must be one of: {', '.join(VALID_PAYMENT_STATUSES)}.",
            )

        payment = db.query(models.Payment).filter(models.Payment.id == id).first()
        if not payment:
            return UpdatePaymentStatus(
                payment=None, success=False, message="Payment not found."
            )

        old_status = payment.status
        payment.status = status

        # On refund, reopen the violation for payment
        if status == "refunded" and payment.violation:
            payment.violation.status = "issued"

        db.commit()
        db.refresh(payment)

        return UpdatePaymentStatus(
            payment=payment,
            success=True,
            message=f"Payment status updated from '{old_status}' to '{status}'.",
        )


class PaymentMutations:
    make_payment = MakePayment.Field()
    update_payment_status = UpdatePaymentStatus.Field()
