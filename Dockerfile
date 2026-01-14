# Image בסיס של Python 3.11
FROM python:3.11-slim

# הגדרת תיקיית עבודה
WORKDIR /app

# העתקת requirements.txt והתקנת תלויות
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# העתקת שאר קוד האפליקציה
COPY . .

# חשיפת פורט 8000
EXPOSE 8000

# פקודת הפעלה - הרצת uvicorn
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
