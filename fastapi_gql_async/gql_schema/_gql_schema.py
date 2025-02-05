from __future__ import annotations
import asyncio
import asyncpg
import graphene
from ddtrace import tracer
from graphql import ResolveInfo
from promise import Promise
from promise.dataloader import DataLoader
from fastapi import FastAPI
from starlette_graphene3 import GraphQLApp

# ✅ Async function to create a new DB connection
async def get_db_connection():
    return await asyncpg.connect(
        database="postgres",
        user="postgres",
        host="localhost",
        port=5432
    )

# ✅ Run Async DB Query with a single connection
async def run_db_query(query: str):
    conn = await get_db_connection()  # Create connection
    results = await conn.fetch(query)
    await conn.close()  # Close after execution
    return results

# ✅ Async Dataloader using a single connection per request
class FamilyMemberDataloader(DataLoader):
    family_name: str
    def __init__(self, family_name: str):
        super().__init__()
        self.family_name = family_name

    @tracer.wrap(name="FamilyMemberDataloader.batch_load_fn")
    async def batch_load_fn(self, keys):
        query = f"""SELECT pg_sleep(5), '{{"familyName": "{self.family_name}"}}'"""
        print(f"Running query: {query}")
        await run_db_query(query)  # ✅ Async DB query with single connection
        return [FamilyMember(first_name='XXX', last_name=self.family_name, role=key) for key in keys]

# ✅ Root Query
class RootQuery(graphene.ObjectType):
    family = graphene.Field(lambda: Family, family_name=graphene.String(required=True))

    async def resolve_family(self, info: ResolveInfo, family_name: str):
        info.context["familyMemberDataLoaders"][family_name] = FamilyMemberDataloader(family_name)
        return Family(family_name=family_name)

# ✅ Family GraphQL Object
class Family(graphene.ObjectType):
    family_name = graphene.String()
    parents = graphene.Field(lambda: Parents)

    async def resolve_parents(self, info: ResolveInfo):
        dataloader = info.context["familyMemberDataLoaders"][self.family_name]
        mom = await dataloader.load("Mom")
        dad = await dataloader.load("Dad")
        return Parents(mom=mom, dad=dad, family_name=self.family_name)

# ✅ Parents Object
class Parents(graphene.ObjectType):
    mom = graphene.Field(lambda: FamilyMember)
    dad = graphene.Field(lambda: FamilyMember)
    family_name = graphene.String()
    children = graphene.Field(graphene.List(lambda: FamilyMember))

    async def resolve_children(self, info: ResolveInfo):
        dataloader = info.context["familyMemberDataLoaders"][self.family_name]
        sister = await dataloader.load("Sister")
        brother = await dataloader.load("Brother")
        return [sister, brother]

# ✅ Family Member Object
class FamilyMember(graphene.ObjectType):
    last_name = graphene.String()
    first_name = graphene.String()
    role = graphene.String()

# ✅ Create GraphQL Schema
schema = graphene.Schema(query=RootQuery)

# ✅ FastAPI App
app = FastAPI()

@app.get("/")
async def health_check():
    return {"message": "GraphQL API with FastAPI & asyncpg (No Pool) is running!"}

# ✅ GraphQL Route
app.add_route("/graphql", GraphQLApp(schema=schema, context_value=lambda request: {
    "familyMemberDataLoaders": {}
}))

