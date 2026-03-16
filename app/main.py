import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import uvicorn
from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse, PlainTextResponse
from graphql import print_schema
from starlette_graphene3 import GraphQLApp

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


@app.get("/", response_class=HTMLResponse)
async def index():
    return (
        "<h2>Smart Traffic Violation Management System</h2>"
        "<p>Visit <a href='/graphiql'>/graphiql</a> to open GraphiQL explorer.</p>"
        "<p>Download the schema SDL at <a href='/schema.graphql'>/schema.graphql</a>.</p>"
    )


@app.get("/graphiql", response_class=HTMLResponse)
async def graphiql():
    return HTMLResponse("""<!DOCTYPE html>
<html>
<head>
  <title>GraphiQL</title>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <link href="https://unpkg.com/graphiql@3/graphiql.min.css" rel="stylesheet" />
</head>
<body style="margin:0">
  <div id="graphiql" style="height:100vh"></div>
  <script crossorigin src="https://unpkg.com/react@18/umd/react.production.min.js"></script>
  <script crossorigin src="https://unpkg.com/react-dom@18/umd/react-dom.production.min.js"></script>
  <script crossorigin src="https://unpkg.com/graphiql@3/graphiql.min.js"></script>
  <script>
    const fetcher = GraphiQL.createFetcher({ url: "/graphql" });
    ReactDOM.createRoot(document.getElementById("graphiql")).render(
      React.createElement(GraphiQL, { fetcher })
    );
  </script>
</body>
</html>""")


# Serve the full GraphQL SDL (type definitions) as plain text.
@app.get("/schema.graphql", response_class=PlainTextResponse)
def graphql_schema_sdl():
    return print_schema(schema.graphql_schema)


# /graphql is exclusively owned by GraphQLApp - no competing GET route
app.mount("/graphql", GraphQLApp(schema=schema))


if __name__ == "__main__":
    init_db()
    print("Database initialized.")
    print("Starting Traffic Violation API on http://127.0.0.1:8000")
    print("GraphiQL explorer: http://127.0.0.1:8000/graphiql")
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)
