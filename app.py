```python
import os
import time
import random
import logging
import requests
from flask import Flask
from pytrends.request import TrendReq
from googleapiclient.discovery import build
from google.oauth2.credentials import Credentials

# ======================================================
# CONFIGURATION
# ======================================================
BLOG_ID = "648239613645416316"
DEESEEK_API_KEY = "sk-2afff136eb77438cb42399dc99287ee4"
PEXELS_API_KEY = "VvyDilkFH2VFvHWHPLY94BRJ9cZDcS2iTRXGlOcb8OK1XmJWEmEZczgZ"
GOOGLE_OAUTH_CLIENT_ID = "689701326899-1dvoo30dpuvnc8c7aclaf4tnsr5ij63q.apps.googleusercontent.com"

POST_INTERVAL_HOURS = 3
TOPIC_CATEGORIES = [
    "Technology", "Sports", "Finance", "Entertainment", "Politics",
    "Health", "Lifestyle", "Travel", "Food", "Science"
]
POSTS_PER_RUN = 5

# ======================================================
# LOGGER SETUP
# ======================================================
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("AutoBlogger")

# ======================================================
# INITIALIZE FLASK APP
# ======================================================
app = Flask(__name__)

# ======================================================
# GOOGLE TRENDS FETCHING (SAFE)
# ======================================================
def get_trending_keywords(limit=10):
    pytrends = TrendReq(hl="en-US", tz=360)
    try:
        df = pytrends.trending_searches(pn="united_states")
        return df[0].head(limit).tolist()
    except Exception as e:
        logger.error(f"Google Trends fetch failed ({e}), using fallback keywords.")
        return random.sample(TOPIC_CATEGORIES, min(limit, len(TOPIC_CATEGORIES)))

# ======================================================
# IMAGE FETCHING FROM PEXELS
# ======================================================
def get_image_for_topic(topic):
    try:
        headers = {"Authorization": PEXELS_API_KEY}
        res = requests.get(f"https://api.pexels.com/v1/search?query={topic}&per_page=1", headers=headers)
        data = res.json()
        return data["photos"][0]["src"]["medium"] if data.get("photos") else None
    except Exception as e:
        logger.error(f"Pexels error: {e}")
        return None

# ======================================================
# CONTENT GENERATION USING DEEPSEEK API
# ======================================================
def generate_post_content(topic):
    try:
        prompt = f"Write a detailed blog post about {topic}, including insights, facts, and real-world relevance."
        headers = {"Authorization": f"Bearer {DEESEEK_API_KEY}"}
        payload = {"model": "deepseek-chat", "input": prompt}
        response = requests.post("https://api.deepseek.com/v1/chat/completions", json=payload, headers=headers)
        content = response.json()["choices"][0]["message"]["content"]
        return content
    except Exception as e:
        logger.error(f"DeepSeek generation failed: {e}")
        return f"{topic} is currently trending! Learn more about it online."

# ======================================================
# POSTING TO BLOGGER
# ======================================================
def post_to_blogger(title, content, image_url=None):
    try:
        creds = Credentials.from_authorized_user_file("token.json")
        service = build("blogger", "v3", credentials=creds)

        body = {
            "kind": "blogger#post",
            "blog": {"id": BLOG_ID},
            "title": title,
            "content": f"<img src='{image_url}' style='max-width:100%;'/><br>{content}" if image_url else content,
        }

        service.posts().insert(blogId=BLOG_ID, body=body, isDraft=False).execute()
        logger.info(f"✅ Posted: {title}")
    except Exception as e:
        logger.error(f"Blogger post failed: {e}")

# ======================================================
# MAIN AUTOMATION LOGIC
# ======================================================
def run_automation():
    logger.info("Starting automated blog post run...")

    trending_topics = get_trending_keywords(limit=POSTS_PER_RUN)
    for topic in trending_topics:
        image = get_image_for_topic(topic)
        content = generate_post_content(topic)
        post_to_blogger(topic, content, image)

    logger.info(f"Sleeping for {POST_INTERVAL_HOURS} hours...")
    time.sleep(POST_INTERVAL_HOURS * 3600)
    run_automation()  # Recursive auto-loop

# ======================================================
# WEB ROUTE (Render keeps this alive)
# ======================================================
@app.route("/")
def home():
    return "✅ Auto Blogger is running on Render and posting every 3 hours!"

# ======================================================
# APP STARTUP
# ======================================================
if __name__ == "__main__":
    port = int(os.getenv("PORT", 5000))
    # Run automation in background
    import threading
    threading.Thread(target=run_automation, daemon=True).start()
    app.run(host="0.0.0.0", port=port)
```
