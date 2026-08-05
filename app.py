from datetime import datetime
from flask import Flask, render_template, request, jsonify
from models import init_db, get_db_connection
from ai import chatbot_answer, mood_recommendation, daily_tip, summarize_article, generate_tags, smart_search_answer, survival_plan_ai, ask_gemini

app = Flask(__name__)


def rows_to_dicts(rows):
    return [dict(row) for row in rows]


@app.before_request
def setup_database_once():
    if not getattr(app, "db_ready", False):
        init_db()
        app.db_ready = True


def all_posts(conn):
    return conn.execute("""
        SELECT posts.*, categories.name AS category
        FROM posts JOIN categories ON posts.category_id = categories.id
        ORDER BY posts.id DESC
    """).fetchall()


def featured_posts(conn, limit=6):
    return conn.execute("""
        SELECT posts.*, categories.name AS category
        FROM posts JOIN categories ON posts.category_id = categories.id
        ORDER BY reading_time DESC, posts.id DESC LIMIT ?
    """, (limit,)).fetchall()


@app.route("/")
def home():
    conn = get_db_connection()
    posts = all_posts(conn)
    categories = conn.execute("SELECT * FROM categories ORDER BY name").fetchall()
    mood_history = conn.execute("SELECT mood, intensity, created_at FROM mood_tracker ORDER BY id DESC LIMIT 5").fetchall()
    conn.close()
    return render_template("index.html", posts=posts, categories=categories, tip=daily_tip(), mood_history=mood_history)


@app.route("/posts")
def posts():
    query = request.args.get("q", "").strip()
    category = request.args.get("category", "").strip()
    conn = get_db_connection()
    params = []
    where = []
    if query:
        where.append("(title LIKE ? OR content LIKE ? OR tags LIKE ? OR categories.name LIKE ?)")
        params += [f"%{query}%", f"%{query}%", f"%{query}%", f"%{query}%"]
    if category:
        where.append("categories.name = ?")
        params.append(category)
    where_sql = " WHERE " + " AND ".join(where) if where else ""
    items = conn.execute(f"""
        SELECT posts.*, categories.name AS category
        FROM posts JOIN categories ON posts.category_id = categories.id
        {where_sql}
        ORDER BY posts.id DESC
    """, params).fetchall()
    categories = conn.execute("SELECT * FROM categories ORDER BY name").fetchall()
    ai_hint = smart_search_answer(query, rows_to_dicts(all_posts(conn))) if query else "Search naturally: halal food, lonely, VPN, exam panic, budget, train trip, Chinese speaking, dorm routine."
    conn.close()
    return render_template("posts.html", posts=items, query=query, category=category, categories=categories, ai_hint=ai_hint)


@app.route("/post/<int:post_id>")
def post_detail(post_id):
    conn = get_db_connection()
    post = conn.execute("""
        SELECT posts.*, categories.name AS category
        FROM posts JOIN categories ON posts.category_id = categories.id
        WHERE posts.id = ?
    """, (post_id,)).fetchone()
    if not post:
        conn.close()
        return "Post not found", 404
    related = conn.execute("""
        SELECT posts.*, categories.name AS category
        FROM posts JOIN categories ON posts.category_id = categories.id
        WHERE posts.id != ? AND (posts.category_id = ? OR posts.tags LIKE ?)
        ORDER BY posts.reading_time DESC LIMIT 4
    """, (post_id, post["category_id"], f"%{post['category']}%" )).fetchall()
    if len(related) < 4:
        related = conn.execute("""
            SELECT posts.*, categories.name AS category
            FROM posts JOIN categories ON posts.category_id = categories.id
            WHERE posts.id != ? ORDER BY RANDOM() LIMIT 4
        """, (post_id,)).fetchall()
    checklist_map = {
        "Food": ["Save two trusted food places near campus.", "Learn one useful ordering sentence in Chinese.", "Prepare one emergency snack plan.", "Ask the AI for a personal halal or comfort-food route."],
        "Study": ["Turn the article into a 3-day study plan.", "Write one deadline in your planner.", "Choose one weak topic to review today.", "Use the GPA or planner tool after reading."],
        "Technology": ["Install or organize the apps mentioned.", "Test one tool before you urgently need it.", "Save your login and recovery options safely.", "Ask AI to make a setup checklist."],
        "Travel": ["Save the destination name in Chinese.", "Screenshot a map route before leaving.", "Check transport time and backup options.", "Open the city maps page for practice."],
        "Language": ["Copy three useful phrases from the guide.", "Practice one phrase out loud today.", "Ask the phrase helper for a natural version.", "Use one sentence in a real situation."],
        "Wellbeing": ["Choose one calming routine for tonight.", "Message one safe person if needed.", "Go outside for a short reset walk.", "Track your mood in the dashboard."],
        "Career": ["Save one portfolio improvement idea.", "Update one CV/project detail.", "Prepare a 30-second project explanation.", "Ask AI for interview practice."]
    }
    mission_map = {
        "Food": "Create a personal food safety map: one canteen option, one restaurant, one emergency snack, and one phrase you can show staff.",
        "Study": "Turn this guide into a small academic mission: one task today, one review session, and one progress check.",
        "Technology": "Build a digital survival setup: app folder, saved contacts, offline copy, and one tested workflow.",
        "Travel": "Create a route confidence mission: Chinese address, screenshot, transport option, and backup plan.",
        "Language": "Pick three sentences from this topic and ask AI to make them natural Chinese with pinyin.",
        "Wellbeing": "Build a gentle support mission: one routine, one safe person, and one place outside your room.",
        "Career": "Create a professional growth mission: one portfolio task, one CV line, and one practice answer."
    }
    tool_map = {"Food":"/posts?q=food", "Study":"/planner", "Technology":"/tools", "Travel":"/cities", "Language":"/tools", "Wellbeing":"/dashboard", "Career":"/assistant"}
    checklist = checklist_map.get(post["category"], ["Choose one idea from this article.", "Apply it today.", "Ask AI for a personal version.", "Save the result."])
    mission_text = mission_map.get(post["category"], "Choose one idea from this article and turn it into a personal action plan.")
    tool_link = tool_map.get(post["category"], "/tools")
    conn.close()
    return render_template("post.html", post=post, related=related, checklist=checklist, mission_text=mission_text, tool_link=tool_link)


@app.route("/assistant")
def assistant():
    return render_template("assistant.html")


@app.route("/dashboard")
def dashboard():
    conn = get_db_connection()
    posts = all_posts(conn)
    mood_history = conn.execute("SELECT mood, intensity, created_at FROM mood_tracker ORDER BY id DESC LIMIT 12").fetchall()
    conn.close()
    return render_template("dashboard.html", posts=posts, mood_history=mood_history)


@app.route("/cities")
def cities():
    return render_template("cities.html")


@app.route("/survival-lab")
def survival_lab():
    return render_template("survival_lab.html")


@app.route("/tools")
def tools():
    return render_template("tools.html")


@app.route("/games")
def games():
    return render_template("games.html")


@app.route("/planner")
def planner():
    return render_template("planner.html")


@app.route("/score-result")
def score_result():
    score = int(request.args.get("score", 72))
    level = request.args.get("level", "Growing Explorer")
    return render_template("score_result.html", score=score, level=level)


@app.route("/api/chat", methods=["POST"])
def api_chat():
    question = request.json.get("question", "").strip()
    if not question:
        return jsonify({"answer": "Type a question first, then I’ll help you."})
    conn = get_db_connection()
    posts = rows_to_dicts(conn.execute("SELECT title, summary, tags FROM posts").fetchall())
    answer = chatbot_answer(question, posts)
    conn.execute("INSERT INTO chat_history(user_message, ai_response, created_at) VALUES (?, ?, ?)", (question, answer, datetime.now().isoformat()))
    conn.commit(); conn.close()
    return jsonify({"answer": answer})


@app.route("/api/mood", methods=["POST"])
def api_mood():
    mood = request.json.get("mood", "stressed")
    conn = get_db_connection()
    posts = rows_to_dicts(conn.execute("SELECT title, summary, tags FROM posts").fetchall())
    recommendation = mood_recommendation(mood, posts)
    conn.execute("INSERT INTO moods(mood, recommendation, created_at) VALUES (?, ?, ?)", (mood, recommendation, datetime.now().isoformat()))
    conn.commit(); conn.close()
    return jsonify({"recommendation": recommendation})


@app.route("/api/mood-tracker", methods=["POST"])
def api_mood_tracker():
    data = request.json
    mood = data.get("mood", "okay")
    note = data.get("note", "")
    intensity = int(data.get("intensity", 5))
    conn = get_db_connection()
    conn.execute("INSERT INTO mood_tracker(mood, note, intensity, created_at) VALUES (?, ?, ?, ?)", (mood, note, intensity, datetime.now().strftime("%Y-%m-%d %H:%M")))
    rows = conn.execute("SELECT mood, note, intensity, created_at FROM mood_tracker ORDER BY id DESC LIMIT 10").fetchall()
    conn.commit(); conn.close()
    return jsonify({"history": rows_to_dicts(rows), "message": "Mood saved. Your tracker is building a small self-care pattern."})


@app.route("/api/survival-score", methods=["POST"])
def api_survival_score():
    answers = [int(x) for x in request.json.get("answers", [])]
    raw = sum(answers)
    score = min(100, max(5, round((raw / max(1, len(answers)*10)) * 100)))
    if score >= 88:
        level, badges = "China Campus Master", ["Campus Navigator", "Budget Boss", "Social Brave", "Study Strategist"]
    elif score >= 70:
        level, badges = "Growing Explorer", ["Routine Builder", "Metro Ready", "Food Finder"]
    elif score >= 45:
        level, badges = "Brave Beginner", ["Starter Pack", "Needs Backup Plan", "Asking Help"]
    else:
        level, badges = "New Survivor", ["Emergency Setup", "Tiny Steps", "Support Needed"]
    plan = survival_plan_ai(score, answers)
    return jsonify({"score": score, "badges": badges, "plan": plan, "level": level})


@app.route("/api/city/<city>")
def api_city(city):
    data = {
        "zhengzhou": {"name":"Zhengzhou", "best":"Affordable life, central transport hub, Henan history, and comfortable student routines.", "spots":["Erqi Square", "Henan Museum", "Zhengzhou University area", "CBD Corn Building", "Yellow River Scenic Area"], "tip":"Use metro lines and keep station names in Chinese.", "image":"https://images.unsplash.com/photo-1508804185872-d7badad00f7d?auto=format&fit=crop&w=1200&q=80"},
        "beijing": {"name":"Beijing", "best":"Top universities, museums, internships, language exposure, and big-city culture.", "spots":["Forbidden City", "Wudaokou", "Summer Palace", "798 Art District", "Sanlitun"], "tip":"Plan more time because distances are large.", "image":"https://images.unsplash.com/photo-1547981609-4b6bfe67ca0b?auto=format&fit=crop&w=1200&q=80"},
        "shanghai": {"name":"Shanghai", "best":"Modern city life, international food, career events, libraries, and weekend city walks.", "spots":["The Bund", "People’s Square", "Tianzifang", "Xuhui", "East Nanjing Road"], "tip":"Set a daily budget before going out; it can get expensive.", "image":"https://images.unsplash.com/photo-1538428494232-9c0d8a3ab403?auto=format&fit=crop&w=1200&q=80"},
        "xian": {"name":"Xi’an", "best":"History, food streets, affordable travel, Muslim Quarter, and culture-heavy weekends.", "spots":["City Wall", "Muslim Quarter", "Terracotta Warriors", "Big Wild Goose Pagoda", "Bell Tower"], "tip":"Great for weekend trips and cultural photos.", "image":"https://images.unsplash.com/photo-1587135941948-670b381f08ce?auto=format&fit=crop&w=1200&q=80"},
        "guangzhou": {"name":"Guangzhou", "best":"Food, warm weather, business opportunities, metro convenience, and diverse communities.", "spots":["Canton Tower", "Beijing Road", "Shamian Island", "Yuexiu Park", "Tianhe"], "tip":"Carry water; summers can feel very humid.", "image":"https://images.unsplash.com/photo-1500530855697-b586d89ba3ee?auto=format&fit=crop&w=1200&q=80"},
        "hangzhou": {"name":"Hangzhou", "best":"Beautiful nature, West Lake, tech culture, calm study cafes, and weekend relaxation.", "spots":["West Lake", "Lingyin Temple", "Xixi Wetland", "Hefang Street", "Binjiang"], "tip":"Perfect when you need a calm reset from study stress.", "image":"https://images.unsplash.com/photo-1596524430615-b46475ddff6e?auto=format&fit=crop&w=1200&q=80"},
        "chengdu": {"name":"Chengdu", "best":"Relaxed lifestyle, food culture, pandas, cafes, and student-friendly hangouts.", "spots":["Panda Base", "Kuanzhai Alley", "People’s Park", "IFS", "Wenshu Monastery"], "tip":"Ask for less spice if you are not used to Sichuan food.", "image":"https://images.unsplash.com/photo-1563245372-f21724e3856d?auto=format&fit=crop&w=1200&q=80"}
    }
    return jsonify(data.get(city.lower(), data["zhengzhou"]))


@app.route("/api/phrase", methods=["POST"])
def api_phrase():
    text = request.json.get("text", "").strip()
    if not text:
        return jsonify({"answer": "Type what you want to say first."})
    prompt = f"""The student wants a practical Chinese phrase for this situation: {text}
Return:
English meaning:
Natural Chinese:
Pinyin:
When to use it:
One polite version:
Do not use markdown stars."""
    return jsonify({"answer": ask_gemini(prompt)})


@app.route("/api/regenerate/<int:post_id>", methods=["POST"])
def regenerate_ai_fields(post_id):
    conn = get_db_connection()
    post = conn.execute("SELECT * FROM posts WHERE id = ?", (post_id,)).fetchone()
    if not post:
        conn.close(); return jsonify({"error": "Post not found"}), 404
    summary = summarize_article(post["title"], post["content"])
    tags = generate_tags(post["title"], post["content"])
    conn.execute("UPDATE posts SET summary = ?, tags = ? WHERE id = ?", (summary, tags, post_id))
    conn.commit(); conn.close()
    return jsonify({"summary": summary, "tags": tags})


import os

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(
        host="0.0.0.0",
        port=port,
        debug=False
    )
