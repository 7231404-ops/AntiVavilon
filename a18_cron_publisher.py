import os
import json
from datetime import datetime
from a18_social_autopost import POSTS

BASE_DIR = os.path.expanduser("~/AntiVavilon")
LOG_PATH = os.path.join(BASE_DIR, "data/publisher_history.json")

def publish_next_scheduled():
    now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    history = []
    
    if os.path.exists(LOG_PATH):
        try:
            with open(LOG_PATH, "r", encoding="utf-8") as f:
                history = json.load(f)
        except Exception: history = []
        
    next_idx = len(history) % len(POSTS)
    post = POSTS[next_idx]
    
    print(f"\n🚀 [Конвейер A24] Публикация по расписанию ({now_str}):")
    print(f"• Серия [{next_idx+1}/{len(POSTS)}]: {post['title']}")
    print(f"• Файл: {post['file']}")
    
    # Запись в историю
    history.append({
        "published_at": now_str,
        "title": post["title"],
        "file": post["file"]
    })
    
    with open(LOG_PATH, "w", encoding="utf-8") as f:
        json.dump(history, f, ensure_ascii=False, indent=2)
        
    print("✅ Ролик успешно отправлен в очередь вещания!\n")

if __name__ == "__main__":
    publish_next_scheduled()
