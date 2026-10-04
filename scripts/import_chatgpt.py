#!/usr/bin/env python3
import json
import sys
import os
import pathlib
import re

def clean_title(title):
    return re.sub(r'[\/*?:"<>| ]', '_', title)[:60]

def parse_chatgpt_json(json_path, out_dir):
    out = pathlib.Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    
    with open(json_path, 'r', encoding='utf-8') as f:
        data = json.load(f)
        
    print(f"📦 Обработка диалогов: {len(data)}")
    count = 0
    for conv in data:
        title = conv.get("title") or f"chat_{conv.get('create_time', count)}"
        fname = clean_title(title) + ".md"
        mapping = conv.get("mapping", {})
        
        messages = []
        for node_id, node in mapping.items():
            msg = node.get("message")
            if not msg:
                continue
            author = msg.get("author", {}).get("role", "unknown")
            content = msg.get("content", {})
            parts = content.get("parts", [])
            text = "".join([p for p in parts if isinstance(p, str)])
            if text.strip():
                prefix = "### 👤 Пользователь:" if author == "user" else "### 🤖 Ассистент:"
                messages.append(f"{prefix}\n\n{text}\n")
                
        if messages:
            target_file = out / fname
            target_file.write_text(f"# {title}\n\n" + "\n---\n\n".join(messages), encoding="utf-8")
            count += 1
            
    print(f"✅ Успешно экспортировано {count} чатов в Markdown: {out_dir}")

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Использование: python3 import_chatgpt.py /путь/к/conversations.json")
        sys.exit(1)
    
    out_path = os.path.expanduser("~/AntiVavilon/knowledge/chats")
    parse_chatgpt_json(sys.argv[1], out_path)
