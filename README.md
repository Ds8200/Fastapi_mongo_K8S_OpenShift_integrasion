# Threat Analysis Microservice

**שם הסטודנט:** [שם מלא]  
**תעודת זהות / מזהה סטודנט:** [ID]  
**קורס / כיתה:** [שם הקורס]

## תיאור הפרויקט

מיקרו-שירות לעיבוד וניתוח נתוני מחבלים עבור יחידות המודיעין של צה"ל. השירות מקבל קובץ CSV המכיל רשומות של מחבלים, מעבד את הנתונים באמצעות pandas, מדרג אותם לפי רמת מסוכנות, מחזיר את 5 המחבלים המסוכנים ביותר, ושומר את התוצאות ב-MongoDB.

## מבנה הפרויקט

```
.
├── main.py                    # אפליקציית FastAPI הראשית
├── models.py                  # מודלי Pydantic לוולידציה
├── db.py                      # מודול לניהול חיבור ל-MongoDB
├── requirements.txt           # תלויות Python
├── k8s/                       # קבצי Kubernetes/OpenShift
│   ├── mongo-statefulset.yaml
│   ├── mongo-service.yaml
│   ├── api-deployment.yaml
│   ├── api-service.yaml
│   └── api-route.yaml
├── screenshots/                # צילומי מסך של הפריסה
├── commands.txt               # פקודות לבנייה ופריסה
├── Dockerfile                 # הגדרת Docker
├── .dockerignore              # קבצים להתעלם ב-Docker
└── .gitignore                 # קבצים להתעלם ב-Git
```

## דרישות מערכת

- Python 3.11 ומעלה
- Docker
- OpenShift CLI (oc)
- גישה ל-OpenShift Cluster

## התקנה והרצה מקומית

1. התקנת תלויות:
```bash
pip install -r requirements.txt
```

2. הגדרת משתני סביבה:
```bash
export MONGO_HOST=localhost
export MONGO_PORT=27017
export MONGO_USERNAME=admin
export MONGO_PASSWORD=secretpass
export MONGO_DB=threat_db
export MONGO_AUTH_SOURCE=admin
```

3. הרצת האפליקציה:
```bash
uvicorn main:app --host 0.0.0.0 --port 8000
```

## בניית Image של Docker

```bash
docker build -t <your-dockerhub-username>/threat-api:v1 .
```

## פריסה ב-OpenShift

1. התחברות ל-OpenShift:
```bash
oc login <openshift-cluster-url>
```

2. יצירת פרויקט:
```bash
oc new-project threat-analysis
```

3. עדכון קובץ api-deployment.yaml עם שם ה-Image שלך

4. פריסת MongoDB:
```bash
oc apply -f k8s/mongo-statefulset.yaml
oc apply -f k8s/mongo-service.yaml
```

5. פריסת API:
```bash
oc apply -f k8s/api-deployment.yaml
oc apply -f k8s/api-service.yaml
oc apply -f k8s/api-route.yaml
```

## שימוש ב-API

### Endpoint: POST /top-threats

**פורמט הבקשה:**
- Content-Type: multipart/form-data
- שדה: file (קובץ CSV)

**דוגמה לקובץ CSV:**
```csv
name,location,danger_rate
Mohammad Abu Maniac,Kuan Yunes,10
Hassan Balboah,Gaza City,9
Ahmed Aiben Imashlo,Rafah,8
```

**תגובה:**
```json
{
  "count": 3,
  "top": [
    {"name": "Mohammad Abu Maniac", "location": "Kuan Yunes", "danger_rate": 10},
    {"name": "Hassan Balboah", "location": "Gaza City", "danger_rate": 9},
    {"name": "Ahmed Aiben Imashlo", "location": "Rafah", "danger_rate": 8}
  ]
}
```

## בדיקת בריאות

```bash
curl http://<route-url>/health
```

## הערות חשובות

- יש לעדכן את `<your-dockerhub-username>` בקובץ `api-deployment.yaml` עם שם המשתמש שלך ב-DockerHub
- יש לוודא ש-MongoDB רץ לפני פריסת ה-API
- כל הפודים צריכים להיות במצב Running לפני שימוש ב-API
