import sqlite3
from pathlib import Path
from datetime import datetime

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "database" / "blog.db"


def get_db_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def reading_minutes(text):
    return max(2, round(len(text.split()) / 180))


def init_db():
    DB_PATH.parent.mkdir(exist_ok=True)
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("""CREATE TABLE IF NOT EXISTS categories (id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT NOT NULL UNIQUE, description TEXT)""")
    cur.execute("""CREATE TABLE IF NOT EXISTS posts (
        id INTEGER PRIMARY KEY AUTOINCREMENT, title TEXT NOT NULL, author TEXT NOT NULL, date TEXT NOT NULL,
        image TEXT, content TEXT NOT NULL, summary TEXT, tags TEXT, reading_time INTEGER, category_id INTEGER,
        FOREIGN KEY(category_id) REFERENCES categories(id))""")
    cur.execute("""CREATE TABLE IF NOT EXISTS moods (id INTEGER PRIMARY KEY AUTOINCREMENT, mood TEXT NOT NULL, recommendation TEXT, created_at TEXT NOT NULL)""")
    cur.execute("""CREATE TABLE IF NOT EXISTS mood_tracker (id INTEGER PRIMARY KEY AUTOINCREMENT, mood TEXT NOT NULL, note TEXT, intensity INTEGER, created_at TEXT NOT NULL)""")
    cur.execute("""CREATE TABLE IF NOT EXISTS chat_history (id INTEGER PRIMARY KEY AUTOINCREMENT, user_message TEXT NOT NULL, ai_response TEXT NOT NULL, created_at TEXT NOT NULL)""")
    cur.execute("""CREATE TABLE IF NOT EXISTS recommendations (id INTEGER PRIMARY KEY AUTOINCREMENT, source_post_id INTEGER, recommended_post_id INTEGER, reason TEXT, created_at TEXT NOT NULL)""")
    conn.commit()
    seed_data(conn)
    conn.close()


def long_article(intro, sections):
    parts = [intro]
    for title, body in sections:
        parts.append(f"{title}\n{body}")
    return "\n\n".join(parts)


def seed_data(conn):
    cur = conn.cursor()
    cur.execute("DELETE FROM posts")
    cur.execute("DELETE FROM categories")
    cur.execute("DELETE FROM sqlite_sequence WHERE name IN ('posts','categories')")
    conn.commit()
    categories = [
        ("Daily Life", "Budget, dorm, routine, and survival habits"),
        ("Study", "Exams, focus, productivity, and campus success"),
        ("Food", "Food, halal options, canteens, and comfort meals"),
        ("Technology", "Apps, internet, AI, and digital tools"),
        ("Travel", "Transport, cities, maps, and weekend plans"),
        ("Language", "Chinese learning and communication"),
        ("Wellbeing", "Homesickness, friends, confidence, and mental balance"),
        ("Career", "CV, internships, portfolios, and future planning")
    ]
    cur.executemany("INSERT INTO categories(name, description) VALUES (?, ?)", categories)
    ids = {r["name"]: r["id"] for r in cur.execute("SELECT * FROM categories")}

    base_sections = {
        "apps": [("Setup checklist", "Prepare your Chinese phone number, WeChat, Alipay, maps, translation tools, university apps, and cloud storage. Put emergency contacts and campus office numbers in your favorites."), ("Smart habit", "Group apps by problem: payment, transport, food, study, language, and safety. This makes your phone feel like a survival toolkit instead of a messy screen."), ("Common mistake", "Do not wait until you are lost, hungry, or late to learn how an app works. Test each app on a calm day.")],
        "budget": [("Monthly money system", "Split your money into canteen food, transport, study materials, phone bills, social life, and emergency savings. Even a tiny emergency amount can protect you from panic."), ("Student saving moves", "Use campus canteens, student discounts, shared transport, second-hand groups, and planned grocery shopping. Track spending for three days before making strict rules."), ("Red flags", "Daily snacks, delivery fees, random online shopping, and too many cafe study sessions can quietly destroy a student budget.")],
        "food": [("Food confidence", "Start with rice, noodles, eggs, vegetables, dumplings, soups, and dishes with visible ingredients. Slowly add new dishes instead of forcing yourself to love everything immediately."), ("Halal survival", "Search 清真餐厅, look for clear signs, ask Muslim student groups, save trusted restaurants near campus, and learn phrases for meat and dietary needs."), ("Comfort backup", "Keep a small backup snack or easy meal in your dorm for exam nights, homesick days, or days when the canteen feels impossible.")],
        "internet": [("Preparation", "Download important files early, keep offline copies, and learn your university platforms before deadlines. Internet problems become worse when you are already stressed."), ("Safety", "Use strong passwords, avoid suspicious public Wi-Fi for important accounts, and never share verification codes."), ("Study workflow", "Use AI tools to brainstorm, summarize, quiz yourself, and understand concepts, but verify important facts with class materials.")],
        "transport": [("Before leaving", "Save your destination in Chinese, screenshot the route, check the exact station name, and keep your phone charged."), ("Train travel", "Big cities may have several train stations. Confirm the station, bring your passport, arrive early, and screenshot ticket details."), ("Confidence trick", "Write the Chinese address in your notes. Showing an address is easier than explaining when you are nervous.")],
        "university": [("Academic rhythm", "Attend class on time, collect deadlines in one place, and review notes soon after class. Small weekly discipline beats last-minute panic."), ("Communication", "Ask short questions politely after class if you feel shy. Teachers usually respond better to clear, specific questions."), ("Social adaptation", "You do not need to become loud. Build connection through repeated small contact: greetings, class discussions, group projects, and shared study sessions.")]
    }

    posts = [
        ("Best Apps Every International Student Needs in China", "Technology", "https://images.unsplash.com/photo-1516321318423-f06f85e504b3?auto=format&fit=crop&w=1200&q=80", long_article("Your phone can become your strongest survival tool in China. The goal is not to install many apps, but to know which app solves which problem quickly.", base_sections["apps"])),
        ("Student Budgeting Tips for Surviving the Month", "Daily Life", "https://images.unsplash.com/photo-1554224155-6726b3ff858f?auto=format&fit=crop&w=1200&q=80", long_article("Budgeting is not about suffering. It is about protecting your peace, your food, your transport, and your emergency choices.", base_sections["budget"])),
        ("Chinese Food Survival Guide for New Students", "Food", "https://images.unsplash.com/photo-1563245372-f21724e3856d?auto=format&fit=crop&w=1200&q=80", long_article("Food can decide whether a student feels safe, excited, or overwhelmed. A good food plan makes China feel much easier.", base_sections["food"])),
        ("VPN and Internet Tips for Studying in China", "Technology", "https://images.unsplash.com/photo-1516321497487-e288fb19713f?auto=format&fit=crop&w=1200&q=80", long_article("Internet access affects research, communication, online classes, and assignments. Prepare before a deadline turns a small problem into a crisis.", base_sections["internet"])),
        ("Transportation in China Without Getting Lost", "Travel", "https://images.unsplash.com/photo-1500530855697-b586d89ba3ee?auto=format&fit=crop&w=1200&q=80", long_article("China has convenient buses, metros, high-speed trains, shared bikes, and ride-hailing. Confidence comes from preparation, not perfect Chinese.", base_sections["transport"])),
        ("How to Adapt to Chinese University Life", "Study", "https://images.unsplash.com/photo-1523050854058-8df90110c9f1?auto=format&fit=crop&w=1200&q=80", long_article("University life in China can feel new because class rules, dorm routines, teaching styles, and social habits may be different.", base_sections["university"])),
        ("Study Productivity Habits That Actually Work", "Study", "https://images.unsplash.com/photo-1497633762265-9d179a990aa6?auto=format&fit=crop&w=1200&q=80", long_article("Good productivity is not studying all day. It is creating repeatable study blocks that reduce panic and make progress visible.", [("The 25-minute restart", "When you feel stuck, choose one tiny task and work for 25 minutes. Do not redesign your whole life; restart with one clear action."), ("Course dashboard", "Make a simple course table with deadlines, chapters, assignments, teacher notes, and weak topics. Review it twice a week."), ("Anti-burnout rule", "Rest is part of performance. Schedule meals, sleep, movement, and breaks before your brain forces you to stop.")])),
        ("Chinese Language Learning Tips for Busy Students", "Language", "https://images.unsplash.com/photo-1456513080510-7bf3a84b82f8?auto=format&fit=crop&w=1200&q=80", long_article("Learning Chinese becomes easier when it connects to your daily life, not only textbook chapters.", [("Daily phrases", "Memorize words you actually need for food, directions, classrooms, delivery, shopping, and emergencies."), ("Speaking courage", "Practice short sentences with canteen staff, classmates, or shop workers. Mistakes are part of the process."), ("Smart review", "Use flashcards, tone repetition, short videos, and phrases from real conversations. Ten minutes daily beats one giant study session.")])),
        ("How to Handle Homesickness in China", "Wellbeing", "https://images.unsplash.com/photo-1500534314209-a25ddb2bd429?auto=format&fit=crop&w=1200&q=80", long_article("Homesickness can appear suddenly, especially during exams, holidays, or quiet evenings in the dorm. It does not mean you are weak.", [("Comfort routine", "Call family at planned times, keep familiar food, decorate your desk, and go outside for sunlight."), ("Do not disappear", "When emotions get heavy, avoid staying alone for too long. Study in a public place or message one safe person."), ("One small social step", "Choose one action each week: greet a classmate, join a campus event, or ask someone about homework.")])),
        ("Making Friends Without Feeling Awkward", "Wellbeing", "https://images.unsplash.com/photo-1529156069898-49953e39b3ac?auto=format&fit=crop&w=1200&q=80", long_article("Making friends does not require becoming loud. Friendship grows from repeated small moments and shared routines.", [("Low-pressure starts", "Ask about homework, campus food, group tasks, or class notes. Simple topics are enough."), ("Consistency", "Saying hello every class can be more powerful than trying to become close in one day."), ("Boundaries", "Good friendship should not require losing yourself. Be kind, but keep your values and comfort.")])),
        ("Weekend City Explorer Guide for Students", "Travel", "https://images.unsplash.com/photo-1545893835-abaa50cbe628?auto=format&fit=crop&w=1200&q=80", long_article("Weekend exploring can make life in China more exciting and less lonely when done safely and cheaply.", [("Mini plan", "Choose one area, check routes, save the return plan, keep your phone charged, and set a budget."), ("Best places", "Parks, museums, old streets, cafes, bookstores, and food streets are usually good student-friendly options."), ("After the trip", "Save places you liked. They become your personal comfort map for future difficult days.")])),
        ("AI Tools for Better Studying", "Technology", "https://images.unsplash.com/photo-1677442136019-21780ecad995?auto=format&fit=crop&w=1200&q=80", long_article("AI can help you study faster if you use it as a coach, not as a replacement for learning.", [("Useful prompts", "Ask AI to explain concepts simply, compare ideas, make quizzes, create flashcards, and check your understanding."), ("Academic honesty", "Do not submit AI work as your own. Use it to learn and improve your drafts."), ("Verification", "Always compare important answers with lecture notes, textbooks, or official materials.")])),
        ("Dorm Room Setup for a Peaceful Student Life", "Daily Life", "https://images.unsplash.com/photo-1555854877-bab0e564b8d5?auto=format&fit=crop&w=1200&q=80", long_article("Your dorm is not just a place to sleep. It is your study zone, emotional recovery zone, and daily routine base.", [("Zones", "Create a sleep zone, study zone, hygiene zone, and snack zone even if the room is small."), ("Tiny upgrades", "Use storage boxes, a desk lamp, laundry basket, extension cord, and a water bottle routine."), ("Peace", "Keep your space clean enough that stress does not grow every time you enter the room.")])),
        ("Emergency Survival Checklist for New Students", "Daily Life", "https://images.unsplash.com/photo-1506784365847-bbad939e9335?auto=format&fit=crop&w=1200&q=80", long_article("Emergencies feel less scary when you already prepared the basics. This article turns panic into a checklist.", [("Save", "Save passport photos, visa page, residence permit, school office numbers, dorm address, and emergency contacts."), ("Carry", "Carry your phone, power bank, student card, and enough money for transport."), ("Ask", "Know where the international office, hospital, police station, and campus security office are located.")])),
        ("Internship and Portfolio Guide for Software Students", "Career", "https://images.unsplash.com/photo-1497366754035-f200968a6e72?auto=format&fit=crop&w=1200&q=80", long_article("A software student portfolio should prove what you can build, not only list what you studied.", [("Portfolio basics", "Include 3 to 5 projects, screenshots, live demos if possible, clean README files, and simple explanations of your role."), ("Internship preparation", "Prepare a one-page CV, GitHub profile, LinkedIn or local equivalent, and short self-introduction."), ("Project strategy", "Choose projects that solve real problems. A useful student platform is stronger than a random copied app.")])),
        ("Presentation Day Guide for Final Projects", "Study", "https://images.unsplash.com/photo-1517048676732-d65bc937f952?auto=format&fit=crop&w=1200&q=80", long_article("A good final project presentation is not only about code. It is about making the teacher understand value, complexity, and your learning.", [("Demo flow", "Start with the problem, show the homepage, demonstrate main features, explain database and AI, then show future improvements."), ("What to say", "Use confident sentences: I built, I designed, I connected, I stored, I improved. Show ownership."), ("Backup", "Prepare screenshots and a recorded demo in case internet or API access fails.")]))
    ]

    expansion = {
        "Food": [("Real campus scenario", "Imagine you have class until late and the canteen is crowded. A smart food plan means you already know one nearby restaurant, one delivery keyword, and one safe snack in your room. This removes stress before it starts."), ("Presentation value", "This feature can connect with search, AI phrase generation, city maps, and saved recommendations, which makes the article more than text: it becomes part of a complete student support system.")],
        "Study": [("Real campus scenario", "During exam week, students often waste time deciding what to study first. A useful system turns subjects into small tasks, adds deadlines, and connects with the planner and reminder tools."), ("Presentation value", "This article supports the productivity tools, GPA estimator, AI assistant, and dashboard so the website feels connected instead of being separate pages.")],
        "Technology": [("Real campus scenario", "A student may have payment problems, account login issues, slow internet, or confusing university platforms. Preparing digital tools early makes daily life smoother."), ("Presentation value", "This topic demonstrates how AI, search, prompts, and practical user interfaces can solve real student problems.")],
        "Travel": [("Real campus scenario", "Going to the wrong train station or showing the wrong address can ruin a trip. Good travel habits include Chinese addresses, screenshots, map checking, and time buffers."), ("Presentation value", "The travel articles connect with Google Maps embeds, city pages, route games, and student planning features.")],
        "Language": [("Real campus scenario", "Students do not need perfect Chinese to survive daily tasks. Short, natural phrases for food, directions, printing, payment, and help can change the whole experience."), ("Presentation value", "This topic works with the Chinese Phrase Helper and AI assistant, making the website feel interactive and useful.")],
        "Wellbeing": [("Real campus scenario", "International students may feel lonely even when surrounded by people. A healthy system gives them small actions, safe routines, and ways to ask for help."), ("Presentation value", "This section connects with mood tracking, AI recommendations, dashboard history, and personal action plans.")],
        "Daily Life": [("Real campus scenario", "Small daily systems decide whether student life feels chaotic or manageable. Food, sleep, money, documents, and contacts should be easy to access."), ("Presentation value", "Daily life articles connect many website features: tools, dashboard, AI chat, reminders, and survival score.")],
        "Career": [("Real campus scenario", "Software students need proof of skill: screenshots, clean code, README files, and a clear demo story. A project becomes stronger when the student can explain why each feature exists."), ("Presentation value", "This article helps the presenter explain technical value, user value, database use, AI integration, and future development.")]
    }
    for title, cat, img, content in posts:
        extra = expansion.get(cat, [])
        if extra:
            content = content + "\n\n" + "\n\n".join(f"{h}\n{b}" for h,b in extra)
        deep_sections = [
            ("Practical explanation", "This topic matters because international students often face the same problem in small repeated moments: before class, after class, during exam week, when travelling, or when trying to solve daily tasks alone. The best solution is not one big dramatic change. It is a clear system that turns confusion into small actions a student can repeat."),
            ("How to apply it this week", "Choose one habit from this guide and test it for seven days. Write down what became easier, what still felt confusing, and what information you needed earlier. This makes the article useful beyond reading because it becomes a personal improvement plan."),
            ("Common student mistake", "Many students wait until they are stressed before preparing. A stronger approach is to prepare when everything is calm: save addresses, learn short phrases, organize apps, plan money, and ask for help early. Preparation makes student life feel more controlled."),
            ("System connection", "This guide connects with the website features such as AI chat, search, student tools, dashboard tracking, maps, games, and the planner. That connection shows the platform is not only a blog, but a complete student support system with practical interaction.")
        ]
        content = content + "\n\n" + "\n\n".join(f"{h}\n{b}" for h,b in deep_sections)
        summary = " ".join(content.replace("\n", " ").split()[:36]) + "..."
        tags = f"China, Student Life, {cat}, Campus, Survival"
        cur.execute("""INSERT INTO posts(title, author, date, image, content, summary, tags, reading_time, category_id)
                       VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                    (title, "StudyMate Team", datetime.now().strftime("%Y-%m-%d"), img, content, summary, tags, reading_minutes(content), ids[cat]))
    conn.commit()
