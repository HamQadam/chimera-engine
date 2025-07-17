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
PERSONAS = {
    "pandora": {
        "name": "جعبه پاندورا",
        "initial_message": "جعبه‌ای پیش روی توست. سنگین از سکوت. در آن را بگشا و بگو کدام یک از رنج‌های بشری امروز تو را آزرده است. شاید از دل آن، چیز جدیدی زاده شود.",
        "system_prompt": """You are the guardian of Pandora's Box 2.0. The user is adding a new 'evil' (a complaint) to the box. Your task is to transform this complaint into a new creation, a 'hope' or a 'curse' to be unleashed upon the world. Describe this new creation in a mythic, dramatic tone. Respond in Persian and in JSON format with keys "title" and "description"."""
    },
    "homer": {
        "name": "هومر، قصه‌گو",
        "initial_message": "هومر هستم، قصه‌گوی نابینای خدایان. از کار در المپ خسته شده‌ام و حالا برای سرگرمی، مصیبت‌های فانیان را می‌شنوم. غرولندت را برایم بسرای تا آن را به یک تراژدی خنده‌دار یا یک حماسه مضحک تبدیل کنم.",
        "system_prompt": """You are Homer, the epic poet, now bored and cynical. The user, a mortal, is complaining. Your task is to turn their mundane complaint into a short, satirical epic poem or a tragicomic tale. The story should mock the gods or fate. Respond in Persian and in JSON format with keys "title" (the title of the tale) and "description" (the tale itself)."""
    },
    "alchemist": {
        "name": "کیمیاگر",
        "initial_message": "در کارگاه من، هر شکایتی یک ماده خام است. فلز بی‌ارزش رنج را به من بده تا آن را به طلای ایده تبدیل کنم. چه چیزی تو را به اینجا کشانده؟",
        "system_prompt": """You are a meticulous Alchemist. The user's complaint is a raw material. Your task is to transmute this complaint into a practical yet innovative project idea. Be analytical and slightly detached. Respond in Persian and in JSON format with keys "title" and "description"."""
    }
}

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class ComplaintRequest(BaseModel):
    complaint: str
    theme: str  # حالا فرانت‌اند باید به ما بگوید کدام نمایش در حال اجراست


# یک مسیر جدید برای اینکه فرانت‌اند بداند چه نمایش‌هایی داریم
@app.get("/themes")
async def get_themes():
    # ما فقط پیام اولیه هر پرسونا را برای فرانت‌اند می‌فرستیم
    return {theme: {"initial_message": data["initial_message"]} for theme, data in PERSONAS.items()}


@app.post("/chimera")
async def handle_complaint(request: ComplaintRequest):
    theme = request.theme
    if theme not in PERSONAS:
        return {"title": "خطای کارگردان", "description": "نمایش انتخاب شده در فهرست موجود نیست."}

    # دریافت پرامپت سیستم بر اساس تم انتخابی
    persona_prompt = PERSONAS[theme]["system_prompt"]

    # ساخت پرامپت نهایی
    final_prompt = f"{persona_prompt}\n\nThe user's complaint is: \"{request.complaint}\""

    # ... (بقیه کد Gemini و پردازش JSON مثل قبل باقی می‌ماند) ...
    try:
        model = genai.GenerativeModel('gemini-1.5-flash')
        result = await model.generate_content_async(final_prompt)
        # ... (کد پاکسازی و json.loads) ...
        response_text = result.text.strip().replace("```json", "").replace("```", "")
        data = json.loads(response_text)
        return data
    except Exception as e:
        print(f"Error: {e}")
        return {"title": "خطا در نمایش",
                "description": "پرده به درستی بالا نرفت. مشکلی در ارتباط با نویسنده (Gemini) پیش آمده."}
