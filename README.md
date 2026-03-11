# Smart Traffic Violation Management System

A GraphQL API for managing traffic violations, vehicles, officers, fines, payments,
and appeals. Built with FastAPI, Graphene 3, SQLAlchemy, and starlette-graphene3.

---

## Problem Statement (Course Brief)

ITM Skills University  
24. SMART TRAFFIC VIOLATION MANAGEMENT SYSTEM

Goal: Create a GraphQL API to manage vehicles, violations, fines, and payments.

Database models needed:
- Vehicle (id, registration_number, owner_name)
- Violation (id, vehicle_id, type, location, date, fine_amount, status)
- Officer (id, name, badge_number)
- Payment (id, violation_id, amount, status)
- Appeal (id, violation_id, reason, status)

Hints:
- Violation status: issued, paid, appealed
- Appeal status: pending, approved, rejected
- Prevent duplicate violation for same incident
- Maintain payment history

Test mutation (issue violation):
```graphql
mutation {
  issueViolation(input: {
    vehicleId: 1
    type: "Over Speeding"
    fineAmount: 2000
  }) {
    violation { id status }
  }
}
```

Expected test cases:
1. Duplicate violation prevention
2. Fine calculation
3. Payment workflow
4. Appeal processing
5. Officer-violation linkage
6. Violation history maintained

B.Tech CSE 2024-28 GraphQL & Graph DB Case Study Semester IV

---

## Step-by-Step GraphQL Backend Case Study

### 1. System Overview

This system provides a GraphQL backend for traffic enforcement and administration.
It allows traffic officers and admins to register vehicles and officers, issue
violations, auto-calculate fines, record payments, and manage appeals. Vehicle
owners interact via a client app or portal to view violation history, pay fines,
and file appeals. Core features include duplicate violation prevention, payment
history, and appeal processing with status tracking.

### 2. Database Design

| Entity   | Attributes |
|----------|------------|
| Vehicle  | id (PK), registration_number (unique), owner_name |
| Officer  | id (PK), name, badge_number (unique) |
| Violation | id (PK), vehicle_id (FK), officer_id (FK, optional), type, location, date, fine_amount, status |
| Payment  | id (PK), violation_id (FK), amount, payment_date, status |
| Appeal   | id (PK), violation_id (FK), reason, status, created_at |

### 3. GraphQL Schema

```graphql
# Simplified SDL (Graphene auto-camelcase enabled; type names may appear as VehicleType, etc.)
type Vehicle {
  id: Int!
  registrationNumber: String!
  ownerName: String!
  violations: [Violation!]!
}

type Officer {
  id: Int!
  name: String!
  badgeNumber: String!
  violations: [Violation!]!
}

type Violation {
  id: Int!
  vehicleId: Int!
  officerId: Int
  type: String!
  location: String
  date: String
  fineAmount: Float!
  status: String!
  vehicle: Vehicle
  officer: Officer
  payments: [Payment!]
  appeals: [Appeal!]
}

type Payment {
  id: Int!
  violationId: Int!
  amount: Float!
  paymentDate: String
  status: String!
  violation: Violation
}

type Appeal {
  id: Int!
  violationId: Int!
  reason: String!
  status: String!
  createdAt: String
  violation: Violation
}

input CreateVehicleInput {
  registrationNumber: String!
  ownerName: String!
}

input UpdateVehicleInput {
  registrationNumber: String
  ownerName: String
}

input CreateOfficerInput {
  name: String!
  badgeNumber: String!
}

input UpdateOfficerInput {
  name: String
  badgeNumber: String
}

input IssueViolationInput {
  vehicleId: Int!
  officerId: Int
  type: String!
  location: String
  fineAmount: Float
  date: String
}

input MakePaymentInput {
  violationId: Int!
  amount: Float!
}

input FileAppealInput {
  violationId: Int!
  reason: String!
}

type VehicleMutationPayload {
  vehicle: Vehicle
  success: Boolean
  message: String
}

type OfficerMutationPayload {
  officer: Officer
  success: Boolean
  message: String
}

type IssueViolationPayload {
  violation: Violation
  success: Boolean
  message: String
  calculatedFine: Float
}

type ViolationStatusPayload {
  violation: Violation
  success: Boolean
  message: String
}

type ViolationAssignmentPayload {
  violation: Violation
  success: Boolean
  message: String
}

type PaymentPayload {
  payment: Payment
  success: Boolean
  message: String
}

type AppealPayload {
  appeal: Appeal
  success: Boolean
  message: String
}

type DeletePayload {
  success: Boolean
  message: String
}

type Query {
  allVehicles: [Vehicle!]!
  vehicle(id: Int!): Vehicle
  vehicleByRegistration(registrationNumber: String!): Vehicle

  allOfficers: [Officer!]!
  officer(id: Int!): Officer
  officerByBadge(badgeNumber: String!): Officer

  allViolations: [Violation!]!
  violation(id: Int!): Violation
  violationsByVehicle(vehicleId: Int!): [Violation!]!
  violationsByStatus(status: String!): [Violation!]!
  violationsByOfficer(officerId: Int!): [Violation!]!
  violationsByType(type: String!): [Violation!]!

  allPayments: [Payment!]!
  payment(id: Int!): Payment
  paymentsByViolation(violationId: Int!): [Payment!]!
  paymentsByStatus(status: String!): [Payment!]!

  allAppeals: [Appeal!]!
  appeal(id: Int!): Appeal
  appealsByStatus(status: String!): [Appeal!]!
  appealsByViolation(violationId: Int!): [Appeal!]!
}

type Mutation {
  createVehicle(input: CreateVehicleInput!): VehicleMutationPayload
  updateVehicle(id: Int!, input: UpdateVehicleInput!): VehicleMutationPayload
  deleteVehicle(id: Int!): DeletePayload

  createOfficer(input: CreateOfficerInput!): OfficerMutationPayload
  updateOfficer(id: Int!, input: UpdateOfficerInput!): OfficerMutationPayload
  deleteOfficer(id: Int!): DeletePayload

  issueViolation(input: IssueViolationInput!): IssueViolationPayload
  updateViolationStatus(id: Int!, status: String!): ViolationStatusPayload
  assignOfficerToViolation(violationId: Int!, officerId: Int!): ViolationAssignmentPayload

  makePayment(input: MakePaymentInput!): PaymentPayload
  updatePaymentStatus(id: Int!, status: String!): PaymentPayload

  fileAppeal(input: FileAppealInput!): AppealPayload
  processAppeal(id: Int!, decision: String!): AppealPayload
}
```

### 4. Implementation

- `app/models.py` defines SQLAlchemy ORM models and relationships.
- `app/database.py` configures the SQLite engine, sessions, and `init_db()`.
- `app/types.py` maps ORM models to Graphene `ObjectType` definitions.
- `app/queries.py` implements read resolvers for all list and detail queries.
- `app/mutations/*.py` implements create/update/delete workflows with validations.
- `app/schema.py` composes the GraphQL schema from Query and Mutation.
- `app/main.py` exposes the FastAPI app, mounts `/graphql`, and serves `/graphiql`.
- `seed.py` inserts sample data for testing.

### 5. Test Execution

Example executions in GraphiQL (IDs and timestamps will vary):

Issue a violation with auto-fine:
```graphql
mutation {
  issueViolation(input: {
    vehicleId: 4
    type: "Drunk Driving"
    location: "Marine Drive, Mumbai"
  }) {
    violation { id status fineAmount }
    success
    message
    calculatedFine
  }
}
```

Example output:
```json
{
  "data": {
    "issueViolation": {
      "violation": {
        "id": 12,
        "status": "issued",
        "fineAmount": 5000.0
      },
      "success": true,
      "message": "Violation 'Drunk Driving' issued to vehicle 4. Fine: INR 5000.0.",
      "calculatedFine": 5000.0
    }
  }
}
```

Duplicate violation prevention (run the same input twice):
```graphql
mutation {
  issueViolation(input: {
    vehicleId: 2
    officerId: 1
    type: "Wrong Parking"
    location: "FC Road, Pune"
    fineAmount: 800
    date: "2025-07-01T09:00:00"
  }) {
    violation { id }
    success
    message
  }
}
```

Example output on second run:
```json
{
  "data": {
    "issueViolation": {
      "violation": null,
      "success": false,
      "message": "Duplicate violation detected. Vehicle 2 already has a 'Wrong Parking' violation at 'FC Road, Pune' on 2025-07-01."
    }
  }
}
```

Payment workflow:
```graphql
mutation {
  makePayment(input: {
    violationId: 12
    amount: 5000
  }) {
    payment { id amount status }
    success
    message
  }
}
```

Example output:
```json
{
  "data": {
    "makePayment": {
      "payment": {
        "id": 7,
        "amount": 5000.0,
        "status": "completed"
      },
      "success": true,
      "message": "Payment of INR 5000 completed. Violation #12 is now marked as paid."
    }
  }
}
```

### 6. Documentation

Workflow:
- Register vehicles and officers.
- Issue violations (auto-fine if not provided) and prevent duplicates.
- Pay fines; violations transition to `paid` and payment history is preserved.
- File appeals; violations move to `appealed` until processed.
- Approve or reject appeals; violations reset to `issued` for admin action.

Validations implemented:
- Vehicle and officer existence checks for violation issuance and assignment workflows.
- Duplicate violation check by vehicle, type, location, and calendar day.
- Violation status restrictions for payments and appeals.
- Payment amount must be greater than or equal to the fine amount.
- Only one pending appeal is allowed per violation.
- Status enums validated for violations, payments, and appeals.

Assumptions:
- Date/time fields are exposed as strings; inputs should be ISO 8601.
- If no date is provided, the current UTC time is used for the violation date.
- Graphene auto-camelcase is enabled (e.g., `vehicle_id` -> `vehicleId`).
- Payment records are append-only to maintain history.

---

## Tech Stack

- Python 3.14+
- FastAPI               (ASGI web framework)
- graphene 3.x          (GraphQL schema and resolvers)
- starlette-graphene3   (GraphQL integration for FastAPI/Starlette)
- SQLAlchemy 2.x        (ORM and database layer)
- SQLite                (default database, easily swappable to PostgreSQL / MySQL)
- Uvicorn               (ASGI web server)
- uv                    (package manager)

---

## Project Structure

```
traffic_management_system/
|-- pyproject.toml          project metadata and dependencies
|-- seed.py                 populates the database with sample data
|-- README.md               this file
|-- app/
    |-- __init__.py
    |-- main.py             FastAPI app entry point
    |-- database.py         SQLAlchemy engine, session factory, and init_db()
    |-- models.py           ORM models: Vehicle, Officer, Violation, Payment, Appeal
    |-- types.py            Graphene ObjectType definitions
    |-- queries.py          Query class with all read resolvers
    |-- schema.py           Combines Query + Mutation into graphene.Schema
    |-- mutations/
        |-- __init__.py     Root Mutation class (combines all domains)
        |-- vehicle_mutations.py
        |-- officer_mutations.py
        |-- violation_mutations.py
        |-- payment_mutations.py
        |-- appeal_mutations.py
```

---

## Database Models

| Model     | Key Fields                                              |
|-----------|--------------------------------------------------------|
| Vehicle   | id, registration_number (unique), owner_name           |
| Officer   | id, name, badge_number (unique)                        |
| Violation | id, vehicle_id, officer_id, type, location, date,      |
|           | fine_amount, status (issued/paid/appealed)              |
| Payment   | id, violation_id, amount, payment_date,                |
|           | status (pending/completed/refunded)                    |
| Appeal    | id, violation_id, reason, status (pending/approved/    |
|           | rejected), created_at                                  |

---

## Setup

### 1. Install uv (if not already installed)

```bash
curl -Lsf https://astral.sh/uv/install.sh | sh
```

### 2. Clone / enter the project directory

```bash
cd traffic_management_system
```

### 3. Install dependencies

```bash
uv sync
```

### 4. Seed the database with sample data

```bash
uv run python seed.py
```

### 5. Start the server

```bash
uv run uvicorn app.main:app --reload --port 8000
```

GraphQL endpoint:
    http://localhost:8000/graphql

The GraphiQL interactive editor is available at:
    http://localhost:8000/graphiql

FastAPI auto-generated REST docs (Swagger UI) are at:
    http://localhost:8000/docs

---

## Violation Statuses

- issued   - violation recorded, fine is pending payment
- paid     - fine has been paid successfully
- appealed - owner has contested the violation

## Appeal Statuses

- pending  - appeal is under review
- approved - appeal accepted
- rejected - appeal denied; owner must pay

## Payment Statuses

- pending   - payment initiated
- completed - payment confirmed
- refunded  - payment reversed (violation returns to 'issued')

---

## Auto Fine Calculation

If fine_amount is omitted when issuing a violation, the system uses these defaults (INR):

| Violation Type    | Default Fine |
|-------------------|-------------|
| Over Speeding     | 2000        |
| Red Light         | 1500        |
| Signal Jump       | 1500        |
| No Helmet         | 500         |
| Wrong Parking     | 800         |
| Drunk Driving     | 5000        |
| No Seatbelt       | 1000        |
| Mobile Phone Use  | 1200        |
| No License        | 3000        |
| Wrong Lane        | 1000        |
| Overloading       | 2000        |
| Rash Driving      | 2500        |
| (any other type)  | 1000        |

---

## All GraphQL Queries

Open GraphiQL at http://localhost:8000/graphiql and run any of the following.

---

### VEHICLE QUERIES

#### Fetch all vehicles

```graphql
query {
  allVehicles {
    id
    registrationNumber
    ownerName
  }
}
```

#### Fetch a vehicle by ID (with violation history)

```graphql
query {
  vehicle(id: 1) {
    id
    registrationNumber
    ownerName
    violations {
      id
      type
      location
      date
      fineAmount
      status
    }
  }
}
```

#### Fetch a vehicle by registration number

```graphql
query {
  vehicleByRegistration(registrationNumber: "MH01AB1234") {
    id
    registrationNumber
    ownerName
    violations {
      id
      type
      status
      fineAmount
    }
  }
}
```

---

### OFFICER QUERIES

#### Fetch all officers

```graphql
query {
  allOfficers {
    id
    name
    badgeNumber
  }
}
```

#### Fetch an officer by ID (with violations issued)

```graphql
query {
  officer(id: 1) {
    id
    name
    badgeNumber
    violations {
      id
      type
      location
      date
      vehicle {
        registrationNumber
        ownerName
      }
    }
  }
}
```

#### Fetch an officer by badge number

```graphql
query {
  officerByBadge(badgeNumber: "MH-1001") {
    id
    name
    badgeNumber
  }
}
```

---

### VIOLATION QUERIES

#### Fetch all violations

```graphql
query {
  allViolations {
    id
    type
    location
    date
    fineAmount
    status
    vehicle {
      registrationNumber
      ownerName
    }
    officer {
      name
      badgeNumber
    }
  }
}
```

#### Fetch a single violation by ID (full detail)

```graphql
query {
  violation(id: 1) {
    id
    type
    location
    date
    fineAmount
    status
    vehicle {
      registrationNumber
      ownerName
    }
    officer {
      name
      badgeNumber
    }
    payments {
      id
      amount
      paymentDate
      status
    }
    appeals {
      id
      reason
      status
      createdAt
    }
  }
}
```

#### Fetch all violations for a vehicle

```graphql
query {
  violationsByVehicle(vehicleId: 1) {
    id
    type
    location
    date
    fineAmount
    status
  }
}
```

#### Fetch violations by status

```graphql
query {
  violationsByStatus(status: "issued") {
    id
    type
    fineAmount
    vehicle {
      registrationNumber
      ownerName
    }
  }
}
```

#### Fetch violations issued by a specific officer

```graphql
query {
  violationsByOfficer(officerId: 1) {
    id
    type
    location
    date
    fineAmount
    status
    vehicle {
      registrationNumber
      ownerName
    }
  }
}
```

#### Fetch violations by type (partial match)

```graphql
query {
  violationsByType(type: "Speeding") {
    id
    type
    fineAmount
    status
    vehicle {
      registrationNumber
    }
  }
}
```

---

### PAYMENT QUERIES

#### Fetch all payments

```graphql
query {
  allPayments {
    id
    violationId
    amount
    paymentDate
    status
  }
}
```

#### Fetch a payment by ID

```graphql
query {
  payment(id: 1) {
    id
    amount
    paymentDate
    status
    violation {
      id
      type
      fineAmount
      vehicle {
        registrationNumber
        ownerName
      }
    }
  }
}
```

#### Fetch all payments for a violation (payment history)

```graphql
query {
  paymentsByViolation(violationId: 2) {
    id
    amount
    paymentDate
    status
  }
}
```

#### Fetch payments by status

```graphql
query {
  paymentsByStatus(status: "completed") {
    id
    amount
    paymentDate
    violation {
      id
      type
      vehicle {
        registrationNumber
      }
    }
  }
}
```

---

### APPEAL QUERIES

#### Fetch all appeals

```graphql
query {
  allAppeals {
    id
    violationId
    reason
    status
    createdAt
  }
}
```

#### Fetch a single appeal by ID

```graphql
query {
  appeal(id: 1) {
    id
    reason
    status
    createdAt
    violation {
      id
      type
      fineAmount
      vehicle {
        registrationNumber
        ownerName
      }
    }
  }
}
```

#### Fetch appeals by status

```graphql
query {
  appealsByStatus(status: "pending") {
    id
    reason
    createdAt
    violation {
      id
      type
      fineAmount
      vehicle {
        registrationNumber
        ownerName
      }
    }
  }
}
```

#### Fetch all appeals for a violation

```graphql
query {
  appealsByViolation(violationId: 3) {
    id
    reason
    status
    createdAt
  }
}
```

---

## All GraphQL Mutations

---

### VEHICLE MUTATIONS

#### Register a new vehicle

```graphql
mutation {
  createVehicle(input: {
    registrationNumber: "MH09XY9999"
    ownerName: "Neha Joshi"
  }) {
    vehicle {
      id
      registrationNumber
      ownerName
    }
    success
    message
  }
}
```

#### Update vehicle details

```graphql
mutation {
  updateVehicle(id: 1, input: {
    ownerName: "Rajesh Kumar (Updated)"
  }) {
    vehicle {
      id
      registrationNumber
      ownerName
    }
    success
    message
  }
}
```

#### Delete a vehicle

```graphql
mutation {
  deleteVehicle(id: 6) {
    success
    message
  }
}
```

---

### OFFICER MUTATIONS

#### Register a new officer

```graphql
mutation {
  createOfficer(input: {
    name: "Inspector Suresh Mehta"
    badgeNumber: "MH-5001"
  }) {
    officer {
      id
      name
      badgeNumber
    }
    success
    message
  }
}
```

#### Update officer details

```graphql
mutation {
  updateOfficer(id: 1, input: {
    name: "Senior Inspector Ramesh Patil"
  }) {
    officer {
      id
      name
      badgeNumber
    }
    success
    message
  }
}
```

#### Delete an officer

```graphql
mutation {
  deleteOfficer(id: 4) {
    success
    message
  }
}
```

---

### VIOLATION MUTATIONS

#### Issue a violation (manual fine amount)

```graphql
mutation {
  issueViolation(input: {
    vehicleId: 1
    type: "Over Speeding"
    fineAmount: 2000
  }) {
    violation {
      id
      status
    }
    success
    message
    calculatedFine
  }
}
```

#### Issue a violation with officer, location, and date

```graphql
mutation {
  issueViolation(input: {
    vehicleId: 3
    officerId: 2
    type: "No Seatbelt"
    location: "Eastern Express Highway, Mumbai"
    fineAmount: 1000
    date: "2025-06-15T10:30:00"
  }) {
    violation {
      id
      type
      location
      date
      fineAmount
      status
      vehicle {
        registrationNumber
        ownerName
      }
      officer {
        name
        badgeNumber
      }
    }
    success
    message
    calculatedFine
  }
}
```

#### Issue a violation without fine amount (auto-calculated)

```graphql
mutation {
  issueViolation(input: {
    vehicleId: 4
    officerId: 1
    type: "Drunk Driving"
    location: "Marine Drive, Mumbai"
  }) {
    violation {
      id
      type
      fineAmount
      status
    }
    success
    message
    calculatedFine
  }
}
```

#### Test duplicate violation prevention

Run this mutation twice with identical inputs. The second attempt will be rejected:

```graphql
mutation {
  issueViolation(input: {
    vehicleId: 2
    officerId: 1
    type: "Wrong Parking"
    location: "FC Road, Pune"
    fineAmount: 800
    date: "2025-07-01T09:00:00"
  }) {
    violation { id }
    success
    message
  }
}
```

Expected on second run:
```json
{
  "data": {
    "issueViolation": {
      "violation": null,
      "success": false,
      "message": "Duplicate violation detected. Vehicle 2 already has a 'Wrong Parking' violation at 'FC Road, Pune' on 2025-07-01."
    }
  }
}
```

#### Update violation status manually

```graphql
mutation {
  updateViolationStatus(id: 1, status: "paid") {
    violation {
      id
      status
    }
    success
    message
  }
}
```

#### Assign an officer to a violation

```graphql
mutation {
  assignOfficerToViolation(violationId: 4, officerId: 3) {
    violation {
      id
      type
      officer {
        name
        badgeNumber
      }
    }
    success
    message
  }
}
```

---

### PAYMENT MUTATIONS

#### Pay a fine

```graphql
mutation {
  makePayment(input: {
    violationId: 1
    amount: 2000
  }) {
    payment {
      id
      amount
      paymentDate
      status
    }
    success
    message
  }
}
```

Full payment workflow (issue then pay):

Step 1 - Issue a new violation:
```graphql
mutation {
  issueViolation(input: {
    vehicleId: 5
    officerId: 2
    type: "Signal Jump"
    location: "Linking Road, Bandra"
    fineAmount: 1500
  }) {
    violation { id fineAmount status }
    success
    message
  }
}
```

Step 2 - Pay the fine using the violation id returned above:
```graphql
mutation {
  makePayment(input: {
    violationId: 9
    amount: 1500
  }) {
    payment {
      id
      amount
      status
    }
    success
    message
  }
}
```

Step 3 - Confirm violation is now 'paid':
```graphql
query {
  violation(id: 9) {
    id
    status
    payments {
      id
      amount
      status
      paymentDate
    }
  }
}
```

#### Update payment status (e.g., process a refund)

```graphql
mutation {
  updatePaymentStatus(id: 1, status: "refunded") {
    payment {
      id
      status
      violation {
        id
        status
      }
    }
    success
    message
  }
}
```

---

### APPEAL MUTATIONS

#### File an appeal against a violation

```graphql
mutation {
  fileAppeal(input: {
    violationId: 4
    reason: "The no-parking sign at this location is obstructed by tree branches and not clearly visible. I was unaware of the restriction."
  }) {
    appeal {
      id
      reason
      status
      createdAt
    }
    success
    message
  }
}
```

#### Full appeal workflow

Step 1 - File the appeal (violation must be in 'issued' status):
```graphql
mutation {
  fileAppeal(input: {
    violationId: 7
    reason: "The traffic signal was non-functional at the time of the incident due to a power outage."
  }) {
    appeal {
      id
      status
    }
    success
    message
  }
}
```

Step 2 - Verify violation is now 'appealed':
```graphql
query {
  violation(id: 7) {
    id
    status
    appeals {
      id
      reason
      status
    }
  }
}
```

Step 3 - Approve or reject the appeal using the appeal id:

Approve:
```graphql
mutation {
  processAppeal(id: 2, decision: "approved") {
    appeal {
      id
      status
      violation {
        id
        status
      }
    }
    success
    message
  }
}
```

Reject:
```graphql
mutation {
  processAppeal(id: 2, decision: "rejected") {
    appeal {
      id
      status
      violation {
        id
        status
      }
    }
    success
    message
  }
}
```

Step 4 - After rejection, the owner pays the fine:
```graphql
mutation {
  makePayment(input: {
    violationId: 7
    amount: 1500
  }) {
    payment {
      id
      amount
      status
    }
    success
    message
  }
}
```

---

## Test Cases

### 1. Duplicate Violation Prevention

Issue the same violation twice for the same vehicle at the same location on the same day.
The second mutation should return success: false with a duplicate message.

### 2. Fine Calculation

Issue a violation without providing fineAmount. The system picks the amount from the
built-in fine table. Check calculatedFine in the response.

### 3. Payment Workflow

- Issue a violation.
- Call makePayment with the correct amount. Violation status becomes 'paid'.
- Try paying again. Expect: "This violation has already been paid."
- Try paying a lesser amount. Expect: amount too low error.
- Refund the payment via updatePaymentStatus. Violation reverts to 'issued'.

### 4. Appeal Processing

- Issue a violation.
- fileAppeal. Violation becomes 'appealed'.
- Try paying while status is 'appealed'. Expect: blocked by appeal error.
- processAppeal with decision: "rejected". Violation resets to 'issued'.
- Pay successfully after rejection.

### 5. Officer-Violation Linkage

- Create an officer with createOfficer.
- Issue a violation and include officerId.
- Query the officer with violations sub-field to confirm linkage.
- Use assignOfficerToViolation to reassign.

### 6. Violation History Maintained

- Run paymentsByViolation to view the full payment log.
- Run appealsByViolation to view all appeal attempts.
- The system preserves all historical records; nothing is deleted on status change.

---

## Running Tests Manually (via curl)

### Issue a violation via curl

```bash
curl -X POST http://localhost:8000/graphql \
  -H "Content-Type: application/json" \
  -d '{
    "query": "mutation { issueViolation(input: { vehicleId: 1, type: \"Over Speeding\", fineAmount: 2000 }) { violation { id status } success message } }"
  }'
```

### Query all violations via curl

```bash
curl -X POST http://localhost:8000/graphql \
  -H "Content-Type: application/json" \
  -d '{"query": "{ allViolations { id type status fineAmount } }"}'
```

---

## Swapping to PostgreSQL

Change the DATABASE_URL in app/database.py:

```python
DATABASE_URL = "postgresql://user:password@localhost:5432/traffic_db"
```

Add the driver:

```bash
uv add psycopg2-binary
# or for async:
uv add asyncpg
```

No other code changes are required.

---

## Notes

- The SQLite database file traffic_violations.db is created automatically on first run.
- Re-running seed.py clears all data and re-inserts fresh records.
- GraphiQL (browser UI) is available at http://localhost:8000/graphiql for interactive testing.
