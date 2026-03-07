import graphene
from sqlalchemy.orm import Session

from app import models
from app.types import VehicleType, OfficerType, ViolationType, PaymentType, AppealType


class Query(graphene.ObjectType):
    # -----------------------------------------------------------------------
    # Vehicle queries
    # -----------------------------------------------------------------------
    all_vehicles = graphene.List(
        VehicleType,
        description="Fetch all registered vehicles.",
    )
    vehicle = graphene.Field(
        VehicleType,
        id=graphene.Int(required=True),
        description="Fetch a single vehicle by its ID.",
    )
    vehicle_by_registration = graphene.Field(
        VehicleType,
        registration_number=graphene.String(required=True),
        description="Fetch a vehicle by its registration number.",
    )

    # -----------------------------------------------------------------------
    # Officer queries
    # -----------------------------------------------------------------------
    all_officers = graphene.List(
        OfficerType,
        description="Fetch all enforcement officers.",
    )
    officer = graphene.Field(
        OfficerType,
        id=graphene.Int(required=True),
        description="Fetch a single officer by ID.",
    )
    officer_by_badge = graphene.Field(
        OfficerType,
        badge_number=graphene.String(required=True),
        description="Fetch an officer by badge number.",
    )

    # -----------------------------------------------------------------------
    # Violation queries
    # -----------------------------------------------------------------------
    all_violations = graphene.List(
        ViolationType,
        description="Fetch all violations in the system.",
    )
    violation = graphene.Field(
        ViolationType,
        id=graphene.Int(required=True),
        description="Fetch a single violation by ID.",
    )
    violations_by_vehicle = graphene.List(
        ViolationType,
        vehicle_id=graphene.Int(required=True),
        description="Fetch all violations for a specific vehicle.",
    )
    violations_by_status = graphene.List(
        ViolationType,
        status=graphene.String(required=True),
        description="Fetch violations filtered by status: issued | paid | appealed.",
    )
    violations_by_officer = graphene.List(
        ViolationType,
        officer_id=graphene.Int(required=True),
        description="Fetch all violations issued by a specific officer.",
    )
    violations_by_type = graphene.List(
        ViolationType,
        type=graphene.String(required=True),
        description="Fetch violations filtered by violation type.",
    )

    # -----------------------------------------------------------------------
    # Payment queries
    # -----------------------------------------------------------------------
    all_payments = graphene.List(
        PaymentType,
        description="Fetch all payment records.",
    )
    payment = graphene.Field(
        PaymentType,
        id=graphene.Int(required=True),
        description="Fetch a single payment by ID.",
    )
    payments_by_violation = graphene.List(
        PaymentType,
        violation_id=graphene.Int(required=True),
        description="Fetch all payments for a specific violation (payment history).",
    )
    payments_by_status = graphene.List(
        PaymentType,
        status=graphene.String(required=True),
        description="Fetch payments filtered by status: pending | completed | refunded.",
    )

    # -----------------------------------------------------------------------
    # Appeal queries
    # -----------------------------------------------------------------------
    all_appeals = graphene.List(
        AppealType,
        description="Fetch all appeal records.",
    )
    appeal = graphene.Field(
        AppealType,
        id=graphene.Int(required=True),
        description="Fetch a single appeal by ID.",
    )
    appeals_by_status = graphene.List(
        AppealType,
        status=graphene.String(required=True),
        description="Fetch appeals filtered by status: pending | approved | rejected.",
    )
    appeals_by_violation = graphene.List(
        AppealType,
        violation_id=graphene.Int(required=True),
        description="Fetch all appeals filed against a specific violation.",
    )

    # =======================================================================
    # Vehicle resolvers
    # =======================================================================

    def resolve_all_vehicles(root, info):
        db: Session = info.context["request"].state.db
        return db.query(models.Vehicle).all()

    def resolve_vehicle(root, info, id):
        db: Session = info.context["request"].state.db
        return db.query(models.Vehicle).filter(models.Vehicle.id == id).first()

    def resolve_vehicle_by_registration(root, info, registration_number):
        db: Session = info.context["request"].state.db
        return (
            db.query(models.Vehicle)
            .filter(models.Vehicle.registration_number == registration_number)
            .first()
        )

    # =======================================================================
    # Officer resolvers
    # =======================================================================

    def resolve_all_officers(root, info):
        db: Session = info.context["request"].state.db
        return db.query(models.Officer).all()

    def resolve_officer(root, info, id):
        db: Session = info.context["request"].state.db
        return db.query(models.Officer).filter(models.Officer.id == id).first()

    def resolve_officer_by_badge(root, info, badge_number):
        db: Session = info.context["request"].state.db
        return (
            db.query(models.Officer)
            .filter(models.Officer.badge_number == badge_number)
            .first()
        )

    # =======================================================================
    # Violation resolvers
    # =======================================================================

    def resolve_all_violations(root, info):
        db: Session = info.context["request"].state.db
        return db.query(models.Violation).all()

    def resolve_violation(root, info, id):
        db: Session = info.context["request"].state.db
        return db.query(models.Violation).filter(models.Violation.id == id).first()

    def resolve_violations_by_vehicle(root, info, vehicle_id):
        db: Session = info.context["request"].state.db
        return (
            db.query(models.Violation)
            .filter(models.Violation.vehicle_id == vehicle_id)
            .all()
        )

    def resolve_violations_by_status(root, info, status):
        db: Session = info.context["request"].state.db
        return (
            db.query(models.Violation)
            .filter(models.Violation.status == status)
            .all()
        )

    def resolve_violations_by_officer(root, info, officer_id):
        db: Session = info.context["request"].state.db
        return (
            db.query(models.Violation)
            .filter(models.Violation.officer_id == officer_id)
            .all()
        )

    def resolve_violations_by_type(root, info, type):
        db: Session = info.context["request"].state.db
        return (
            db.query(models.Violation)
            .filter(models.Violation.type.ilike(f"%{type}%"))
            .all()
        )

    # =======================================================================
    # Payment resolvers
    # =======================================================================

    def resolve_all_payments(root, info):
        db: Session = info.context["request"].state.db
        return db.query(models.Payment).all()

    def resolve_payment(root, info, id):
        db: Session = info.context["request"].state.db
        return db.query(models.Payment).filter(models.Payment.id == id).first()

    def resolve_payments_by_violation(root, info, violation_id):
        db: Session = info.context["request"].state.db
        return (
            db.query(models.Payment)
            .filter(models.Payment.violation_id == violation_id)
            .all()
        )

    def resolve_payments_by_status(root, info, status):
        db: Session = info.context["request"].state.db
        return (
            db.query(models.Payment)
            .filter(models.Payment.status == status)
            .all()
        )

    # =======================================================================
    # Appeal resolvers
    # =======================================================================

    def resolve_all_appeals(root, info):
        db: Session = info.context["request"].state.db
        return db.query(models.Appeal).all()

    def resolve_appeal(root, info, id):
        db: Session = info.context["request"].state.db
        return db.query(models.Appeal).filter(models.Appeal.id == id).first()

    def resolve_appeals_by_status(root, info, status):
        db: Session = info.context["request"].state.db
        return (
            db.query(models.Appeal)
            .filter(models.Appeal.status == status)
            .all()
        )

    def resolve_appeals_by_violation(root, info, violation_id):
        db: Session = info.context["request"].state.db
        return (
            db.query(models.Appeal)
            .filter(models.Appeal.violation_id == violation_id)
            .all()
        )
