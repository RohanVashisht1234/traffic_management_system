import uvicorn
from fastapi import FastAPI
from fastapi.requests import Request
from fastapi.responses import HTMLResponse
from starlette_graphene3 import GraphQL, make_graphiql_handler

from app.database import SessionLocal, init_db
from app.schema import schema

app = FastAPI(title="Smart Traffic Violation Management System")


@app.middleware("http")
async def db_session_middleware(request: Request, call_next):
    db = SessionLocal()
    request.state.db = db
    try:
        response = await call_next(request)
    finally:
        db.close()
    return response


def get_context(request: Request) -> dict:
    return {"request": request, "db": request.state.db}


@app.get("/", response_class=HTMLResponse)
async def index():
    return (
        "<h2>Smart Traffic Violation Management System</h2>"
        "<p>Visit <a href='/graphql'>/graphql</a> to open GraphiQL explorer.</p>"
    )


app.mount("/graphql", GraphQL(schema, context_value=get_context, on_get=make_graphiql_handler()))


if __name__ == "__main__":
    init_db()
    print("Database initialized.")
    print("Starting Traffic Violation API on http://127.0.0.1:8000")
    print("GraphiQL explorer: http://127.0.0.1:8000/graphql")
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)
