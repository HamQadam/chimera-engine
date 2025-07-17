# main.py
import os
from fastapi import FastAPI
from pydantic import BaseModel
from fastapi.middleware.cors import CORSMiddleware
import google.generativeai as genai
from dotenv import load_dotenv

load_dotenv()

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
if not GEMINI_API_KEY:
    raise ValueError("کلید API جمینای پیدا نشد. لطفا در فایل .env تعریفش کن.")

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
    try:
        model = genai.GenerativeModel('gemini-1.5-flash')

        prompt = f"""You are 'The Alchemist' of the Chimera project. A user has submitted a complaint born from frustration. Your task is to transmute this frustration into a whimsical, absurd, or innovative project idea. Do not solve the direct problem. Find the emotional core of the complaint and build from there. The user's complaint is: "{request.complaint}". Respond with a project idea that is both imaginative and buildable. **Crucially, start your final idea with the exact phrase "ایده پروژه:"**. Before that phrase, you can have your own reasoning, but the final, user-facing idea must begin with that keyword."""

        result = await model.generate_content_async(prompt)

        # --- تغییر اصلی اینجاست ---

        full_reply = result.text  # اینجا تمام حرف‌های کائنات را می‌شنویم

        # کلمه جادویی برای پیدا کردن گوهر نهایی
        idea_keyword = "ایده پروژه:"

        # آیا گوهری در این حرف‌ها هست؟
        if idea_keyword in full_reply:
            # اگر هست، فقط همان بخش را برمی‌گردانیم
            start_index = full_reply.find(idea_keyword)
            final_idea = full_reply[start_index:]
            return {"reply": final_idea}
        else:
            # اگر به هر دلیلی کلمه جادویی نبود، کل پاسخ را به عنوان پشتیبان برمی‌گردانیم
            return {"reply": full_reply}

    except Exception as e:
        print(f"Error: {e}")
        return {"reply": "خطایی در ارتباط با اِتِر رخ داد. شاید فرکانس‌ها ضعیف است."}


@app.get("/")
def read_root():
    return {"message": "سیستم عصبی کیمِرا فعال است و حالا کمتر حرف می‌زند..."}