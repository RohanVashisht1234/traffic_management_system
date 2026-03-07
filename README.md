# Smart Traffic Violation Management System

A GraphQL API for managing traffic violations, vehicles, officers, fines, payments,
and appeals. Built with Python, Graphene 3, Starlette, and SQLAlchemy.

---

## Tech Stack

- Python 3.11+
- graphene 3.x          (GraphQL schema and resolvers)
- FastAPI               (ASGI web framework, dependency injection, auto docs)
- SQLAlchemy 2.x        (ORM and database layer)
- SQLite                (default database, easily swappable to PostgreSQL / MySQL)
- Uvicorn               (ASGI web server)
- uv                    (package manager)

---

## Project Structure

```
traffic_violation_system/
|-- pyproject.toml          project metadata and dependencies
|-- seed.py                 populates the database with sample data
|-- README.md               this file
|-- app/
    |-- __init__.py
    |-- main.py             Starlette app entry point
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
cd traffic_violation_system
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

The GraphiQL interactive editor is available at:
    http://localhost:8000/graphql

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

Open GraphiQL at http://localhost:8000/graphql and run any of the following.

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
- GraphiQL (browser UI) is available at http://localhost:8000/graphql for interactive testing.
