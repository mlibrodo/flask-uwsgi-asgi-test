from __future__ import annotations
import graphene
from ddtrace import tracer
from graphql import ResolveInfo

from promise import Promise
from promise.dataloader import DataLoader
import psycopg2

def get_db_connection():
    return psycopg2.connect(
        dbname="postgres",
        user="postgres",
        host="localhost",
        port=5432
    )

def run_db_query(query):
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute(query)
    results = cur.fetchall()
    conn.close()
    return results

class FamilyMemberDataloader(DataLoader):
    family_name: str
    def __init__(self, family_name: str):
        super().__init__()
        self.family_name = family_name

    @tracer.wrap(name="FamilyMemberDataloader.batch_load_fn")
    def batch_load_fn(self, keys):
        query = f"""SELECT pg_sleep(5), '{{"familyName": "{self.family_name}"}}'"""
        print(f"Running query {query} for key {keys}")
        run_db_query(query)  # synchronous DB query
        return Promise.resolve([FamilyMember(first_name='XXX', last_name=self.family_name, role=key) for key in keys])


class RootQuery(graphene.ObjectType):
    family = graphene.Field(lambda: Family, family_name=graphene.String(required=True))

    def resolve_family(self, info: ResolveInfo, family_name: str):

        info.context['familyMemberDataLoaders'][family_name] = FamilyMemberDataloader(family_name=family_name)  # set the dataloader for the family members
        return Family(family_name=family_name)


class Family(graphene.ObjectType):
    family_name = graphene.String()
    parents = graphene.Field(lambda: Parents)

    def resolve_parents(self, info: ResolveInfo):
        mom = info.context['familyMemberDataLoaders'][self.family_name].load("Mom")
        dad = info.context['familyMemberDataLoaders'][self.family_name].load("Dad")
        return Promise.all([mom, dad]).then(lambda results: Parents(mom=results[0], dad=results[1], family_name=self.family_name))

class Parents(graphene.ObjectType):
    mom = graphene.Field(lambda: FamilyMember)
    dad = graphene.Field(lambda: FamilyMember)
    family_name = graphene.String()
    children = graphene.Field(graphene.List(lambda: FamilyMember))

    def resolve_children(self, info: ResolveInfo):
        sister = info.context['familyMemberDataLoaders'][self.family_name].load("Sister")
        brother = info.context['familyMemberDataLoaders'][self.family_name].load("Brother")
        return Promise.all([sister, brother])


class FamilyMember(graphene.ObjectType):
    last_name = graphene.String()
    first_name = graphene.String()
    role = graphene.String()



schema = graphene.Schema(query=RootQuery)


