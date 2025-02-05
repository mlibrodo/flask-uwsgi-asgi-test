from ._gql_schema import schema as gql_schema

# {
#    librodo:family(familyName:"Librodo") {
#     parents {
#       mom {
#         firstName
#         lastName
#         role
#       }
# 			dad {
#         firstName
#         lastName
#         role
#       }
#       children {
#         firstName
#         lastName
#         role
#       }
#     }
#   }
# 	anotherFamily:family(familyName:"anotherFamily") {
#     parents {
#       mom {
#         firstName
#         lastName
#         role
#       }
# 			dad {
#         firstName
#         lastName
#         role
#       }
#       children {
#         firstName
#         lastName
#         role
#       }
#     }
#   }
#
# }

__all__ = ['gql_schema']