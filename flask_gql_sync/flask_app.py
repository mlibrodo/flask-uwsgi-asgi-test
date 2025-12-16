from ddtrace import patch
from ddtrace import config

from flask import Flask
# from flask_graphql import GraphQLView

patch(flask=True)
patch(psycopg=True)
config.flask['service_name'] = 'LIBRODO-flask-graphql-sync'

# from flask_gql_sync.gql_schema import gql_schema

app = Flask(__name__)

app.add_url_rule('/', view_func=lambda: 'Hello, World!')
# ✅ Configure the `/api/graphql` route with Flask-GraphQL
# app.add_url_rule(
#     "/api/graphql",
#     view_func=GraphQLView.as_view(
#         "graphql",
#         schema=gql_schema,
#         graphiql=True,  # Enable the interactive GraphQL UI
#         get_context=lambda: {
#             "familyMemberDataLoaders": dict(),
#         }
#     ),
# )

if __name__ == "__main__":
    app.run(debug=True, port=8000)

