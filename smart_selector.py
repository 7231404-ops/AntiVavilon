import os
import glob
import random

BASE = os.path.expanduser('~/AntiVavilon/media/radio')
STATE_FILE = os.path.expanduser('~/AntiVavilon/media/last_state.txt')

def get_last_state():
    if os.path.exists(STATE_FILE):
        with open(STATE_FILE, 'r') as f:
            return f.read().strip()
    return "track"

def set_last_state(state):
    with open(STATE_FILE, 'w') as f:
        f.write(state)

def get_next_track():
    last_state = get_last_state()

    intros = glob.glob(os.path.join(BASE, 'intros/talkshow_*.mp3'))
    
    # Разделяем четко: частушки отдельно, остальные вокальные треки отдельно
    chastushki = glob.glob(os.path.join(BASE, 'comedy/suno_*.mp3'))
    other_vocal = glob.glob(os.path.join(BASE, 'covers/*.mp3')) + \
                  glob.glob(os.path.join(BASE, 'tracks/*/*vocal*.mp3'))

    # Чередование
    if last_state == "track" and intros:
        set_last_state("intro")
        return random.choice(intros)

    set_last_state("track")
    
    # Выбираем из всех доступных вокальных файлов
    all_vocal = chastushki + other_vocal
    if all_vocal:
        return random.choice(all_vocal)

    all_tracks = glob.glob(os.path.join(BASE, '**/*.mp3'), recursive=True)
    return random.choice(all_tracks) if all_tracks else None

if __name__ == '__main__':
    print(f"[Выбор]: {get_next_track()}")
