from flask import Flask
from flask_graphql import GraphQLView

from .gql_schema import gql_schema

app = Flask(__name__)

# ✅ Configure the `/api/graphql` route with Flask-GraphQL
app.add_url_rule(
    "/api/graphql",
    view_func=GraphQLView.as_view(
        "graphql",
        schema=gql_schema,
        graphiql=True,  # Enable the interactive GraphQL UI
        get_context=lambda: {
            "familyMemberDataLoaders": dict(),
        }
    ),
)

# ✅ Run Flask App
if __name__ == "__main__":
    app.run(debug=True, port=8000)
