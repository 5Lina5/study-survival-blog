import os
import re
import time
import requests
from functools import lru_cache
from dotenv import load_dotenv

load_dotenv()

API_KEY = os.getenv("GEMINI_API_KEY", "AIzaSyBOyeK8DJp26LXwxWk4FH83fXm7_YAJYKE").strip()
BASE_URL = os.getenv("GEMINI_BASE_URL", "https://generativelanguage.googleapis.com/").rstrip("/")
MODEL = os.getenv("GEMINI_MODEL", "gemini-3-flash-preview").strip()
AI_TIMEOUT_SECONDS = int(os.getenv("AI_TIMEOUT_SECONDS", "25"))
AI_ENABLED = os.getenv("AI_ENABLED", "true").lower() == "true"
FALLBACK_MODELS = [m.strip() for m in os.getenv("GEMINI_FALLBACK_MODELS", "gemini-2.5-flash,gemini-2.0-flash,gemini-1.5-flash").split(",") if m.strip()]

SYSTEM_STYLE = """
You are StudyMate China, a smart Gemini-powered assistant for international students living and studying in China.

Answer rules:
- Be specific, practical, supportive, and student-friendly.
- Do not use markdown stars such as ** or ***.
- Use clean paragraphs and short bullet lists.
- Put every bullet on its own line.
- Do not repeat the same answer.
- Answer any student-life question, even if it is not exactly in the blog.
- When helpful, recommend one or two exact article titles from the blog.
- Keep most answers under 180 words unless the student asks for details.
"""


def clean_ai_text(text: str) -> str:
    if not text:
        return "I had trouble generating an answer. Try asking again with a little more detail."
    text = text.replace("***", "").replace("**", "").replace("__", "")
    text = re.sub(r"\r\n", "\n", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    text = re.sub(r"(?<!\n)([-•])\s+", r"\n\1 ", text)
    text = re.sub(r"^[#>*`\s]+", "", text, flags=re.MULTILINE)
    return text.strip()


def _smart_local_answer(prompt: str) -> str:
    p = prompt.lower()
    topics = {
        "food": ["Chinese Food Survival Guide for New Students", "Search Qingzhen/清真 near your campus.", "Save two trusted restaurants and one backup snack plan.", "Learn phrases for meat, spice, allergies, and dietary needs."],
        "halal": ["Chinese Food Survival Guide for New Students", "Search 清真餐厅 and check signs before ordering.", "Ask senior Muslim students for reliable places.", "Keep a halal snack backup during busy school days."],
        "lonely": ["Making Friends Without Feeling Awkward", "Choose one low-pressure social action today.", "Study in a public place instead of staying isolated.", "Message one safe person honestly but briefly."],
        "homesick": ["How to Handle Homesickness in China", "Make a small comfort routine after class.", "Call family at a planned time instead of waiting until emotions explode.", "Go outside for sunlight, food, or a short walk."],
        "exam": ["Study Productivity Habits That Actually Work", "Pick one 25-minute task and start now.", "Make a tiny checklist for tonight only.", "Review class notes before trying new material."],
        "money": ["Student Budgeting Tips for Surviving the Month", "Split money into food, transport, study, and emergency parts.", "Use the canteen more often.", "Track spending for three days before changing everything."],
        "transport": ["Transportation in China Without Getting Lost", "Save the destination in Chinese.", "Screenshot your route before leaving.", "Check the exact train station name because big cities have several."],
        "language": ["Chinese Language Learning Tips for Busy Students", "Learn phrases you will use today.", "Practice one sentence in real life.", "Do not wait until you feel fluent to speak."],
    }
    for key, vals in topics.items():
        if key in p:
            title, *steps = vals
            return f"A good place to start is: {title}.\n\n" + "\n".join(f"- {s}" for s in steps) + "\n\nAsk me your exact situation and I’ll turn it into a simple plan."
    return "Here is a practical student-life plan:\n\n- Tell me the exact problem: study, food, money, language, transport, friendship, or homesickness.\n- I will recommend the best article and give you steps that match your situation.\n- Choose one small action you can finish in 10 minutes."


def _model_candidates():
    seen=[]
    for m in [MODEL] + FALLBACK_MODELS:
        if m and m not in seen:
            seen.append(m)
    return seen


@lru_cache(maxsize=160)
def ask_gemini_cached(prompt: str) -> str:
    if not AI_ENABLED or not API_KEY:
        return _smart_local_answer(prompt)

    full_prompt = f"{SYSTEM_STYLE}\n\n{prompt}"
    payload = {
        "contents": [{"role": "user", "parts": [{"text": full_prompt}]}],
        "generationConfig": {"temperature": 0.78, "topP": 0.9, "maxOutputTokens": 2048}
    }
    last_error = None
    for model in _model_candidates():
        for api_version in ("v1beta", "v1"):
            url = f"{BASE_URL}/{api_version}/models/{model}:generateContent?key={API_KEY}"
            try:
                response = requests.post(url, json=payload, timeout=AI_TIMEOUT_SECONDS)
                if response.status_code == 404:
                    last_error = f"{model} not found on {api_version}"
                    continue
                response.raise_for_status()
                data = response.json()
                text = data.get("candidates", [{}])[0].get("content", {}).get("parts", [{}])[0].get("text", "")
                if text.strip():
                    return clean_ai_text(text)
            except Exception as exc:
                last_error = str(exc)
                continue
    print("Gemini API error:", last_error)
    return _smart_local_answer(prompt)


def ask_gemini(prompt: str) -> str:
    return ask_gemini_cached(prompt[:9000])


def summarize_article(title: str, content: str) -> str:
    return ask_gemini(f"Summarize this article in 3 short useful sentences.\nTitle: {title}\nArticle: {content}")


def generate_tags(title: str, content: str) -> str:
    return ask_gemini(f"Generate exactly 6 clean tags. Return comma-separated words only. No hashtags.\nTitle: {title}\nArticle: {content}")


def chatbot_answer(question: str, posts: list) -> str:
    post_context = "\n".join([f"- {p['title']}: {p['summary']} Tags: {p.get('tags','')}" for p in posts])
    prompt = f"""Available blog articles:
{post_context}

Student question:
{question}

Give a fresh, direct answer. Do not repeat a food answer unless the student asked about food. Recommend article titles only if relevant. Format nicely with short paragraphs and bullets."""
    return ask_gemini(prompt)


def mood_recommendation(mood: str, posts: list) -> str:
    post_context = "\n".join([f"- {p['title']}: {p['summary']}" for p in posts])
    prompt = f"""The student selected this mood/problem: {mood}
Blog articles:
{post_context}

Return in this exact style:
A warm one-sentence response.

Recommended articles:
- Title 1
- Title 2

Tiny action plan:
- Step 1
- Step 2
- Step 3"""
    return ask_gemini(prompt)


def survival_plan_ai(score: int, answers: list) -> list:
    fallback = ["Set up payment and maps", "Save three food backups", "Build a weekly study routine", "Ask one safe person for help"]
    prompt = f"A student got a China survival score of {score}/100 from answers {answers}. Give exactly 4 short next missions, each under 9 words, no numbering."
    text = ask_gemini(prompt)
    banned = ("practical student-life plan", "tell me the exact problem", "recommend the best article", "choose one small action")
    lines = [l.strip("-• 1234567890. ") for l in text.splitlines() if l.strip()]
    lines = [l for l in lines if 3 <= len(l) <= 80 and not any(b in l.lower() for b in banned)]
    result = []
    for item in lines + fallback:
        if item not in result:
            result.append(item)
        if len(result) == 4:
            break
    return result


def smart_search_answer(query: str, posts: list) -> str:
    post_context = "\n".join([f"- {p['title']}: {p['summary']}" for p in posts])
    return ask_gemini(f"A student searched: {query}\nPosts:\n{post_context}\nSuggest the best matching articles and explain briefly why.")


def daily_tip() -> str:
    tips = [
        "Save your dorm address in Chinese so you can show it to taxi drivers.",
        "Keep offline copies of assignments before deadlines.",
        "Learn one useful phrase before leaving your dorm each day.",
        "Check campus group chats daily so you do not miss announcements.",
        "Use the university canteen when you want to save money fast.",
        "Screenshot your bus, metro, or train route before leaving campus.",
        "Prepare one comfort routine for difficult homesick days."
    ]
    return tips[int(time.time()) % len(tips)]
