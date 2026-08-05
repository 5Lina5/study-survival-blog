# AI-Powered Study Survival Blog for International Students in China

A professional Flask + SQLite + Gemini AI project for a university Software Engineering final project.

## New premium expansion features

- Real Gemini AI assistant with fallback Gemini models
- 16 long articles with images, categories, summaries, tags, and related posts
- Interactive article checklist and AI summary/tag regeneration
- Full feature pages: Dashboard, Cities, Tools, Games, Planner, Survival Lab
- Real Google Maps embeds for Zhengzhou, Beijing, Shanghai, Xi'an, Guangzhou, Hangzhou, and Chengdu
- Animated China Survival Score result page
- Mood-based AI recommendations and mood tracker
- Student tools: budget calculator, phrase helper, packing checklist, GPA estimator
- Mini games: Chinese phrase quiz, budget challenge, memory cards, checklist race
- LocalStorage weekly planner
- Dark/light mode
- Instagram, email, and WeChat QR contact footer
- Clear custom favicon

## How to run in PyCharm

1. Extract the ZIP file.
2. Open the extracted folder in PyCharm.
3. Open the PyCharm terminal.
4. Create a virtual environment:

```bash
python -m venv venv
```

5. Activate it on Windows:

```bash
venv\Scripts\activate
```

6. Install requirements:

```bash
pip install -r requirements.txt
```

7. Check `.env` and make sure your Gemini settings are there.

8. Run:

```bash
python app.py
```

9. Open:

```text
http://127.0.0.1:5000
```

## Important pages for presentation

- `/` homepage
- `/assistant` Gemini assistant
- `/posts` article library
- `/dashboard` analytics dashboard
- `/cities` real city maps
- `/tools` student tools
- `/games` survival mini games
- `/planner` weekly planner
- `/survival-lab` animated score test

## Presentation tip

Show the homepage first, then AI assistant, city maps, article page, survival lab result, tools, and games. Explain that the project combines blog content, AI, database, recommendation logic, maps, UI/UX, and interactive learning tools.

## Premium Final Upgrade Notes

This version keeps the previous design but upgrades the weak parts:

- Larger transparent favicon.
- Clear footer contact buttons for Instagram, WeChat, and email.
- WeChat QR modal is optimized for clear scanning and mobile display.
- Draggable floating AI bubble. Drag it anywhere; double-click to open the assistant.
- Clickable gallery with popup stories.
- Real Google Maps embeds on the city page.
- Bigger tools center with phrase AI, budget tool, GPA estimator, and browser notifications.
- Working mini-games: survival quiz, Chinese memory, and route rescue.
- Bigger animated survival result page.
- More articles with longer content and images.
- Improved mobile responsive layout.

## Phone Testing

The website can open on your phone while your computer is running Flask.

1. Connect your phone and computer to the same Wi-Fi.
2. Run the app using:

```bash
python app.py
```

3. Find your computer IP address.
   On Windows:

```bash
ipconfig
```

Look for IPv4 Address, for example `192.168.1.20`.

4. On your phone browser open:

```text
http://192.168.1.20:5000
```

If it does not open, allow Python/Flask through Windows Firewall.

## Can it keep running without PyCharm?

Locally, it runs only while the Flask command is active. To keep it online all the time, deploy it to a hosting platform such as Render, PythonAnywhere, Railway, or a VPS. For a university demo, running it from PyCharm is normal.

## Browser Notifications

The reminder tool stores planner notifications in the browser and uses browser notification permission. For production deployment, it can be extended with server-side push notifications and scheduled background jobs.


## Final focused repair notes
- Live Campus Mode uses a real local MP4 file: `static/videos/campus_mode.mp4`.
- The Budget Rescue Calculator starts from one total monthly budget and automatically divides it into categories.
- The AI buddy bubble is restored and can be dragged or clicked to open the assistant.
- Article pages keep expanded writing content without adding repeated image sections.
