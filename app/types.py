import graphene


class VehicleType(graphene.ObjectType):
    """GraphQL type for a registered vehicle."""

    id = graphene.Int()
    registration_number = graphene.String()
    owner_name = graphene.String()
    violations = graphene.List(lambda: ViolationType)

    def resolve_violations(root, info):
        return root.violations


class OfficerType(graphene.ObjectType):
    """GraphQL type for a traffic enforcement officer."""

    id = graphene.Int()
    name = graphene.String()
    badge_number = graphene.String()
    violations = graphene.List(lambda: ViolationType)

    def resolve_violations(root, info):
        return root.violations


class ViolationType(graphene.ObjectType):
    """GraphQL type for a traffic violation.

    status values: issued | paid | appealed
    """

    id = graphene.Int()
    vehicle_id = graphene.Int()
    officer_id = graphene.Int()
    type = graphene.String()
    location = graphene.String()
    date = graphene.String()
    fine_amount = graphene.Float()
    status = graphene.String()
    vehicle = graphene.Field(VehicleType)
    officer = graphene.Field(OfficerType)
    payments = graphene.List(lambda: PaymentType)
    appeals = graphene.List(lambda: AppealType)

    def resolve_date(root, info):
        return root.date.isoformat() if root.date else None

    def resolve_vehicle(root, info):
        return root.vehicle

    def resolve_officer(root, info):
        return root.officer

    def resolve_payments(root, info):
        return root.payments

    def resolve_appeals(root, info):
        return root.appeals


class PaymentType(graphene.ObjectType):
    """GraphQL type for a fine payment.

    status values: pending | completed | refunded
    """

    id = graphene.Int()
    violation_id = graphene.Int()
    amount = graphene.Float()
    payment_date = graphene.String()
    status = graphene.String()
    violation = graphene.Field(ViolationType)

    def resolve_payment_date(root, info):
        return root.payment_date.isoformat() if root.payment_date else None

    def resolve_violation(root, info):
        return root.violation


class AppealType(graphene.ObjectType):
    """GraphQL type for a violation appeal.

    status values: pending | approved | rejected
    """

    id = graphene.Int()
    violation_id = graphene.Int()
    reason = graphene.String()
    status = graphene.String()
    created_at = graphene.String()
    violation = graphene.Field(ViolationType)

    def resolve_created_at(root, info):
        return root.created_at.isoformat() if root.created_at else None

    def resolve_violation(root, info):
        return root.violation
