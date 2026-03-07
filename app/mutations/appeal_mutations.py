import graphene
from sqlalchemy.orm import Session

from app import models
from app.types import AppealType

VALID_APPEAL_DECISIONS = {"approved", "rejected"}


class FileAppealInput(graphene.InputObjectType):
    violation_id = graphene.Int(required=True)
    reason = graphene.String(required=True, description="Grounds for contesting the violation.")


class FileAppeal(graphene.Mutation):
    """File an appeal against a traffic violation.

    Rules:
    - Violation must not already be 'paid'.
    - Only one pending appeal is allowed per violation at a time.
    - On success, violation status is automatically updated to 'appealed'.
    """

    class Arguments:
        input = FileAppealInput(required=True)

    appeal = graphene.Field(AppealType)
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
            return FileAppeal(
                appeal=None, success=False, message="Violation not found."
            )

        if violation.status == "paid":
            return FileAppeal(
                appeal=None,
                success=False,
                message="Cannot appeal a violation that has already been paid.",
            )

        # Prevent duplicate pending appeal
        existing = (
            db.query(models.Appeal)
            .filter(
                models.Appeal.violation_id == input.violation_id,
                models.Appeal.status == "pending",
            )
            .first()
        )
        if existing:
            return FileAppeal(
                appeal=None,
                success=False,
                message=f"A pending appeal (id: {existing.id}) already exists for violation {input.violation_id}.",
            )

        appeal = models.Appeal(
            violation_id=input.violation_id,
            reason=input.reason,
            status="pending",
        )
        db.add(appeal)

        # Flag the violation as under appeal
        violation.status = "appealed"

        db.commit()
        db.refresh(appeal)

        return FileAppeal(
            appeal=appeal,
            success=True,
            message=(
                f"Appeal filed successfully for violation {input.violation_id}. "
                "Violation status updated to 'appealed'."
            ),
        )


class ProcessAppeal(graphene.Mutation):
    """Process (approve or reject) a pending appeal.

    Outcome:
    - approved: violation is reset to 'issued' for admin to waive or close.
    - rejected: violation is reset to 'issued' so the owner must pay the fine.
    """

    class Arguments:
        id = graphene.Int(required=True)
        decision = graphene.String(
            required=True,
            description="Decision on the appeal: 'approved' or 'rejected'.",
        )

    appeal = graphene.Field(AppealType)
    success = graphene.Boolean()
    message = graphene.String()

    def mutate(root, info, id, decision):
        db: Session = info.context["request"].state.db

        if decision not in VALID_APPEAL_DECISIONS:
            return ProcessAppeal(
                appeal=None,
                success=False,
                message=f"Invalid decision '{decision}'. Must be 'approved' or 'rejected'.",
            )

        appeal = db.query(models.Appeal).filter(models.Appeal.id == id).first()
        if not appeal:
            return ProcessAppeal(
                appeal=None, success=False, message="Appeal not found."
            )

        if appeal.status != "pending":
            return ProcessAppeal(
                appeal=None,
                success=False,
                message=f"Appeal has already been processed with decision '{appeal.status}'.",
            )

        appeal.status = decision

        # Update the violation based on the decision
        violation = appeal.violation
        if violation:
            violation.status = "issued"  # Reset to issued in both cases for further admin action

        db.commit()
        db.refresh(appeal)

        if decision == "approved":
            msg = (
                f"Appeal #{id} approved. Violation #{violation.id if violation else '?'} "
                "has been reset to 'issued' for further administrative processing (e.g., waiving)."
            )
        else:
            msg = (
                f"Appeal #{id} rejected. Violation #{violation.id if violation else '?'} "
                "has been reset to 'issued'. The owner is required to pay the fine."
            )

        return ProcessAppeal(appeal=appeal, success=True, message=msg)


class AppealMutations:
    file_appeal = FileAppeal.Field()
    process_appeal = ProcessAppeal.Field()
