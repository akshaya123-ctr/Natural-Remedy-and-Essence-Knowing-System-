from pymongo import MongoClient
def naturals_database():
    client = MongoClient("mongodb://localhost:27017/")
    return client["natural_remedies"]
