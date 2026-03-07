from starlette.applications import Starlette
from starlette.middleware import Middleware
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import HTMLResponse
from starlette.routing import Mount, Route
from starlette_graphene3 import GraphQL, make_graphiql_handler

from app.database import SessionLocal, init_db
from app.schema import schema


# ---------------------------------------------------------------------------
# Middleware: attach a SQLAlchemy session to every request, clean up after.
# ---------------------------------------------------------------------------

class DBSessionMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        db = SessionLocal()
        request.state.db = db
        try:
            response = await call_next(request)
        finally:
            db.close()
        return response


# ---------------------------------------------------------------------------
# GraphQL context: expose the per-request DB session to all resolvers.
# ---------------------------------------------------------------------------

def get_context(request: Request) -> dict:
    return {"request": request, "db": request.state.db}


# ---------------------------------------------------------------------------
# Index page
# ---------------------------------------------------------------------------

async def index(request: Request) -> HTMLResponse:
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
# GraphQL ASGI app (GraphiQL enabled on GET /graphql)
# ---------------------------------------------------------------------------

graphql_app = GraphQL(
    schema,
    context_value=get_context,
    on_get=make_graphiql_handler(),
)

# ---------------------------------------------------------------------------
# Starlette application
# ---------------------------------------------------------------------------

app = Starlette(
    debug=True,
    routes=[
        Route("/", index),
        Mount("/graphql", graphql_app),
    ],
    middleware=[
        Middleware(DBSessionMiddleware),
    ],
    on_startup=[init_db],
)
