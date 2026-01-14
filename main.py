"""
אפליקציית FastAPI לעיבוד נתוני מחבלים
"""
import os
import io
import pandas as pd
from fastapi import FastAPI, UploadFile, File, HTTPException, status
from fastapi.responses import JSONResponse
from pymongo.errors import ConnectionFailure
from db import get_mongo_client, insert_threats
from models import ThreatModel, TopThreatsResponse

# יצירת אפליקציית FastAPI
app = FastAPI(
    title="Terrorists API",
    description="מיקרו-שירות לעיבוד וניתוח נתוני מחבלים",
    version="1.0.0"
)


@app.post("/top-threats", response_model=TopThreatsResponse)
async def top_threats(file: UploadFile = File(...)):
    """
    מקבל קובץ CSV של מחבלים, מעבד אותו ומחזיר את 5 המסוכנים ביותר
    
    Args:
        file: קובץ CSV להעלאה
        
    Returns:
        TopThreatsResponse: תגובה עם 5 המחבלים המסוכנים ביותר
        
    Raises:
        HTTPException: במקרה של שגיאות שונות
    """
    # בדיקה שקובץ סופק
    if not file:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No file provided"
        )
    
    # בדיקה שהקובץ הוא CSV
    if not file.filename.endswith('.csv'):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid CSV file"
        )
    
    try:
        # קריאת קובץ CSV ל-DataFrame
        # קריאת תוכן הקובץ לזיכרון
        contents = await file.read()
        # המרה ל-DataFrame
        df = pd.read_csv(io.BytesIO(contents))
        
        # בדיקה שקיים עמודת danger_rate
        if 'danger_rate' not in df.columns:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="CSV file must contain 'danger_rate' column"
            )
        
        # מיון לפי danger_rate בסדר יורד
        df_sorted = df.sort_values(by='danger_rate', ascending=False)
        
        # בחירת 5 השורות העליונות
        df_top = df_sorted.head(5)
        
        # המרה לרשימת מילונים וולידציה באמצעות Pydantic
        valid_threats = []
        for _, row in df_top.iterrows():
            try:
                # יצירת מודל Pydantic עם ולידציה
                threat = ThreatModel(
                    name=str(row.get('name', '')),
                    location=str(row.get('location', '')),
                    danger_rate=int(row.get('danger_rate', 0))
                )
                valid_threats.append(threat)
            except Exception as e:
                # דילוג על שורות לא תקינות
                continue
        
        # יצירת תגובה
        response = TopThreatsResponse(
            count=len(valid_threats),
            top=valid_threats
        )
        
        # שמירה ב-MongoDB
        try:
            client = get_mongo_client()
            db = client[os.getenv('MONGO_DB', 'threat_db')]
            collection = db['top_threats']
            
            # הכנסת הרשומות
            insert_threats(collection, valid_threats)
            
            # סגירת חיבור
            client.close()
        except ConnectionFailure:
            # אם MongoDB לא זמין, מחזירים שגיאה 503
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="Database unavailable"
            )
        
        return response
        
    except pd.errors.EmptyDataError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid CSV file"
        )
    except pd.errors.ParserError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid CSV file"
        )
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Internal server error: {str(e)}"
        )


@app.get("/health")
async def health_check():
    """
    בדיקת בריאות של השירות
    """
    return {"status": "healthy"}
