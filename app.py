import time
import random
import requests
from datetime import datetime
from googleapiclient.discovery import build
from google.oauth2.credentials import Credentials

# ========== CONFIGURATION ==========
DEEPSEEK_API_KEY = "sk-2afff136eb77438cb42399dc99287ee4"
PEXELS_API_KEY = "VvyDilkFH2VFvHWHPLY94BRJ9cZDcS2iTRXGlOcb8OK1XmJWEmEZczgZ"
BLOG_ID = "-648239613645416316"
OAUTH_CLIENT_ID = "689701326899-1dvoo30dpuvnc8c7aclaf4tnsr5ij63q.apps.googleusercontent.com"

# Topics to generate posts for
TOPICS = [
    "Technology", "Sports", "Finance", "Entertainment", "Politics",
    "Health", "Lifestyle", "Travel", "Food", "Science"
]

# ==================================

def get_trending_topic(topics):
    """Pick a random topic to simulate a Google Trends fetch."""
    return random.choice(topics)

def generate_post_content(topic):
    """Generate post text using DeepSeek API."""
    prompt = f"Write a 500-word engaging blog post about the latest trends in {topic}. Make it informative and SEO friendly."

    url = "https://api.deepseek.com/v1/chat/completions"
    headers = {"Authorization": f"Bearer {DEEPSEEK_API_KEY}", "Content-Type": "application/json"}
    data = {
        "model": "deepseek-chat",
        "messages": [{"role": "user", "content": prompt}],
        "temperature": 0.7
    }

    response = requests.post(url, headers=headers, json=data)
    if response.status_code == 200:
        content = response.json()["choices"][0]["message"]["content"]
        return content
    else:
        print("DeepSeek error:", response.text)
        return f"Error generating content for {topic}"

def get_image_url(topic):
    """Fetch a random image from Pexels related to the topic."""
    headers = {"Authorization": PEXELS_API_KEY}
    params = {"query": topic, "per_page": 1}
    response = requests.get("https://api.pexels.com/v1/search", headers=headers, params=params)
    if response.status_code == 200:
        photos = response.json().get("photos", [])
        if photos:
            return photos[0]["src"]["medium"]
    return None

def post_to_blogger(title, content, image_url):
    """Post content to Blogger using Google API."""
    # Placeholder for OAuth credentials (replace with your token JSON)
    creds = Credentials.from_authorized_user_file("token.json")

    service = build("blogger", "v3", credentials=creds)
    body = {
        "kind": "blogger#post",
        "blog": {"id": BLOG_ID},
        "title": title,
        "content": f'<img src="{image_url}" alt="{title}"><br>{content}'
    }

    post = service.posts().insert(blogId=BLOG_ID, body=body, isDraft=False).execute()
    print(f"✅ Posted: {title} → {post['url']}")

def main():
    while True:
        print(f"\n⏰ Running at {datetime.now()}...")
        topic = get_trending_topic(TOPICS)
        print(f"🧠 Generating post for: {topic}")

        content = generate_post_content(topic)
        image_url = get_image_url(topic)

        if image_url:
            post_to_blogger(topic, content, image_url)
        else:
            print("⚠️ No image found, skipping post.")

        # Wait 3 hours before next post (10800 seconds)
        print("😴 Sleeping 3 hours...\n")
        time.sleep(10800)

if __name__ == "__main__":
    main()
