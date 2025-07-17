# main.py
import os
import json
from fastapi import FastAPI
from pydantic import BaseModel
from fastapi.middleware.cors import CORSMiddleware
import google.generativeai as genai
from dotenv import load_dotenv

load_dotenv()

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
if not GEMINI_API_KEY:
    raise ValueError("کلید API جمینای پیدا نشد.")

genai.configure(api_key=GEMINI_API_KEY)

app = FastAPI()

origins = ["https://stage.chimera.cityscape.ir"]
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class ComplaintRequest(BaseModel):
    complaint: str


@app.post("/chimera")
async def handle_complaint(request: ComplaintRequest):
    # --- فرمان جدید و بسیار دقیق‌تر ---
    prompt = f"""
    You are 'The Alchemist', a core component of the Chimera project.
    The user's complaint is in Persian: "{request.complaint}"

    Your tasks are:
    1.  **Analyze the complaint:** Find the emotional or philosophical core of the user's frustration.
    2.  **Generate a project idea:** Create a whimsical, absurd, or innovative project idea based on your analysis.
    3.  **Respond in JSON format:** Your entire output MUST be a single valid JSON object with two keys: "title" and "description".
    4.  **Respond in Persian:** Both the title and description must be in Persian.

    Do not add any text or markdown formatting before or after the JSON object.
    """

    print(request.complaint)
    try:
        model = genai.GenerativeModel('gemini-1.5-flash')
        result = await model.generate_content_async(prompt)

        # --- پردازش پاسخ JSON ---
        response_text = result.text.strip()

        # پاکسازی برای اطمینان از اینکه فقط JSON باقی می‌ماند
        if response_text.startswith("```json"):
            response_text = response_text[7:]
        if response_text.endswith("```"):
            response_text = response_text[:-3]

        # تبدیل رشته JSON به دیکشنری پایتون
        data = json.loads(response_text)

        # ارسال دیکشنری به فرانت‌اند
        return data

    except (json.JSONDecodeError, Exception) as e:
        print(f"Error: {e}")
        # در صورت خطا، یک پاسخ جایگزین می‌فرستیم
        return {
            "title": "خطا در کیمیاگری",
            "description": "کیمیاگر امروز گیج شده و نتوانست ایده را به درستی قالب‌بندی کند. لطفاً دوباره تلاش کن."
        }