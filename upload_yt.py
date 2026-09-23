import sys
import os
import json
import pickle
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload

SCOPES = ['https://www.googleapis.com/auth/youtube.upload']

def get_authenticated_service():
    creds = None
    token_path = os.path.expanduser('~/AntiVavilon/token.pickle')
    client_secrets = os.path.expanduser('~/AntiVavilon/client_secrets.json')

    if os.path.exists(token_path):
        with open(token_path, 'rb') as token:
            creds = pickle.load(token)

    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            with open(client_secrets, 'r') as f:
                config = json.load(f)
            
            # Подгоняем структуру под installed app, если скачался web/other client
            key_type = list(config.keys())[0]
            if key_type not in ['installed', 'web']:
                print(f"[ERROR] Неподдерживаемый тип ключа: {key_type}")
                sys.exit(1)
                
            flow = InstalledAppFlow.from_client_config(config, SCOPES)
            creds = flow.run_local_server(port=0, open_browser=False)
            
        with open(token_path, 'wb') as token:
            pickle.dump(creds, token)

    return build('youtube', 'v3', credentials=creds)

def upload_video(file_path, title, description):
    if not os.path.exists(file_path):
        print(f"[ERROR] Файл не найден: {file_path}")
        sys.exit(1)

    youtube = get_authenticated_service()

    body = {
        'snippet': {
            'title': title,
            'description': description,
            'tags': ['AntiVavilon', 'A18Mesh', 'Shorts', 'Cyberpunk'],
            'categoryId': '24'
        },
        'status': {
            'privacyStatus': 'public',
            'selfDeclaredMadeForKids': False
        }
    }

    media = MediaFileUpload(file_path, chunksize=-1, resumable=True, mimetype='video/mp4')
    request = youtube.videos().insert(part=','.join(body.keys()), body=body, media_body=media)

    print(f"[START] Публикация файла: {file_path}")
    response = None
    while response is None:
        status, response = request.next_chunk()
        if status:
            print(f"[PROGRESS] Передано: {int(status.progress() * 100)}%")

    print(f"\n[OK] Узел успешно опубликован в YouTube Shorts!")
    print(f"Ссылка: https://youtu.be/{response.get('id')}")

if __name__ == '__main__':
    if len(sys.argv) < 4:
        print("Использование: python upload_yt.py <путь_к_видео> <название> <описание>")
        sys.exit(1)
    upload_video(sys.argv[1], sys.argv[2], sys.argv[3])
