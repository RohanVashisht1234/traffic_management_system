from typing import Any

from fastapi import FastAPI, Depends, Request
from fastapi.responses import HTMLResponse, JSONResponse
from sqlalchemy.orm import Session

from app.database import get_db, init_db
from app.schema import schema

app = FastAPI(
    title="Smart Traffic Violation Management System",
    description="GraphQL API for managing vehicles, violations, fines, payments, and appeals.",
    version="1.0.0",
)


@app.on_event("startup")
def startup() -> None:
    """Create database tables on first run."""
    init_db()


# ---------------------------------------------------------------------------
# GraphQL endpoint - POST /graphql
# ---------------------------------------------------------------------------


@app.post("/graphql")
async def graphql_endpoint(
    request: Request,
    db: Session = Depends(get_db),
) -> JSONResponse:
    """Execute a GraphQL query or mutation."""
    body: dict[str, Any] = await request.json()

    query = body.get("query")
    variables = body.get("variables")
    operation_name = body.get("operationName")

    if not query:
        return JSONResponse(
            {"errors": [{"message": "No query provided."}]},
            status_code=400,
        )

    result = schema.execute(
        query,
        variables=variables,
        operation_name=operation_name,
        context={"db": db, "request": request},
    )

    response: dict[str, Any] = {"data": result.data}
    if result.errors:
        response["errors"] = [
            {"message": str(e), "locations": getattr(e, "locations", None)}
            for e in result.errors
        ]

    status_code = 200 if not result.errors else 400
    return JSONResponse(response, status_code=status_code)


# ---------------------------------------------------------------------------
# GraphiQL IDE - GET /graphql
# ---------------------------------------------------------------------------

GRAPHIQL_HTML = """
<!DOCTYPE html>
<html lang="en">
<head>
  <title>GraphiQL - Traffic Violation System</title>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <link rel="stylesheet" href="https://unpkg.com/graphiql/graphiql.min.css" />
  <style>
    html, body, #app { height: 100%; margin: 0; overflow: hidden; }
  </style>
</head>
<body>
  <div id="app"></div>
  <script crossorigin src="https://unpkg.com/react@18/umd/react.development.js"></script>
  <script crossorigin src="https://unpkg.com/react-dom@18/umd/react-dom.development.js"></script>
  <script crossorigin src="https://unpkg.com/graphiql/graphiql.min.js"></script>
  <script>
    const fetcher = GraphiQL.createFetcher({ url: "/graphql" });
    ReactDOM.createRoot(document.getElementById("app")).render(
      React.createElement(GraphiQL, { fetcher })
    );
  </script>
</body>
</html>
"""


@app.get("/graphql", response_class=HTMLResponse, include_in_schema=False)
async def graphiql() -> HTMLResponse:
    """Serve the GraphiQL interactive IDE."""
    return HTMLResponse(GRAPHIQL_HTML)


# ---------------------------------------------------------------------------
# Index page
# ---------------------------------------------------------------------------


@app.get("/", response_class=HTMLResponse, include_in_schema=False)
async def index() -> HTMLResponse:
    """Landing page with a link to the GraphQL endpoint."""
    return HTMLResponse("""
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <title>Traffic Violation System</title>
</head>
<body>
  <h1>Smart Traffic Violation Management System</h1>
  <p><a href="/graphql">Click here to go to the GraphQL endpoint</a></p>
</body>
</html>
""")


# ---------------------------------------------------------------------------
# Health check
# ---------------------------------------------------------------------------


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok", "service": "Traffic Violation Management System"}
