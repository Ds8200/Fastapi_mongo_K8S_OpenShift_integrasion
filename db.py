"""
מודול לניהול חיבור ל-MongoDB
"""
import os
from pymongo import MongoClient
from pymongo.errors import ConnectionFailure, ServerSelectionTimeoutError


def get_mongo_client():
    """
    יוצר חיבור ל-MongoDB על בסיס משתני סביבה
    
    Returns:
        MongoClient: לקוח MongoDB מחובר
        
    Raises:
        ConnectionFailure: אם לא ניתן להתחבר ל-MongoDB
    """
    # קריאת משתני סביבה
    mongo_host = os.getenv('MONGO_HOST', 'mongo-0.mongo')
    mongo_port = int(os.getenv('MONGO_PORT', '27017'))
    mongo_username = os.getenv('MONGO_USERNAME', 'admin')
    mongo_password = os.getenv('MONGO_PASSWORD', 'secretpass')
    mongo_db = os.getenv('MONGO_DB', 'threat_db')
    mongo_auth_source = os.getenv('MONGO_AUTH_SOURCE', 'admin')
    
    # בניית connection string
    connection_string = (
        f"mongodb://{mongo_username}:{mongo_password}"
        f"@{mongo_host}:{mongo_port}/{mongo_db}?authSource={mongo_auth_source}"
    )
    
    try:
        # יצירת לקוח MongoDB
        client = MongoClient(
            connection_string,
            serverSelectionTimeoutMS=5000  # timeout של 5 שניות
        )
        # בדיקת חיבור
        client.admin.command('ping')
        return client
    except (ConnectionFailure, ServerSelectionTimeoutError) as e:
        raise ConnectionFailure(f"לא ניתן להתחבר ל-MongoDB: {str(e)}")


def insert_threats(collection, threats):
    """
    מכניס רשומות של מחבלים לאוסף MongoDB
    
    Args:
        collection: אוסף MongoDB
        threats: רשימה של מילונים עם נתוני מחבלים
        
    Returns:
        InsertManyResult: תוצאות ההכנסה
    """
    if not threats:
        return None
    
    # המרת מודלי Pydantic למילונים
    documents = [threat.model_dump() for threat in threats]
    
    # הכנסה לאוסף
    result = collection.insert_many(documents)
    return result
