# main.py
import os
from fastapi import FastAPI
from pydantic import BaseModel
from fastapi.middleware.cors import CORSMiddleware
import google.generativeai as genai
from dotenv import load_dotenv


# برای خواندن متغیرهای محیطی از فایل .env
load_dotenv()

# کلید API خود را از کائنات (یا همان فایل .env) دریافت کن
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
if not GEMINI_API_KEY:
    raise ValueError("کلید API جمینای پیدا نشد. لطفا در فایل .env تعریفش کن.")

genai.configure(api_key=GEMINI_API_KEY)

# خلق کالبد اصلی اپلیکیشن
app = FastAPI()

# اجازه دادن به چهره (React) برای صحبت با سیستم عصبی (FastAPI)
# این بخش برای جلوگیری از خطای CORS حیاتی است
origins = [
    "https://stage.chimera.cityscape.ir",  # آدرس پیش‌فرض اپلیکیشن React
]
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# تعریف ساختار داده‌ای که از فرانت‌اند انتظار داریم
class ComplaintRequest(BaseModel):
    complaint: str


# اینجا مسیر اصلی کیمیاگری است
@app.post("/chimera")
async def handle_complaint(request: ComplaintRequest):
    """
    اینجا شکایت خام را می‌گیرد و با جادوی جمینای به ایده تبدیل می‌کند.
    """
    try:
        model = genai.GenerativeModel('gemini-1.5-flash')

        # همان فرمان کیمیاگری همیشگی
        prompt = f"""You are 'The Alchemist' of the Chimera project. A user has submitted a complaint born from frustration. Your task is to transmute this frustration into a whimsical, absurd, or innovative project idea. Do not solve the direct problem. Find the emotional core of the complaint and build from there. The user's complaint is: "{request.complaint}". Respond with a project idea that is both imaginative and buildable. Start your response with "ایده پروژه:"."""

        result = await model.generate_content_async(prompt)

        return {"reply": result.text}
    except Exception as e:
        print(f"Error: {e}")
        return {"reply": "خطایی در ارتباط با اِتِر رخ داد. شاید فرکانس‌ها ضعیف است."}


@app.get("/")
def read_root():
    return {"message": "سیستم عصبی کیمِرا فعال است..."}