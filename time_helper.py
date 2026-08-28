#!/usr/bin/env python3
import datetime

def get_time_phrase():
    now = datetime.datetime.now()
    hours = now.hour
    minutes = now.minute

    # Склонение минут
    if 11 <= minutes % 100 <= 14:
        m_word = "минут"
    else:
        last_digit = minutes % 10
        if last_digit == 1:
            m_word = "минута"
        elif last_digit in [2, 3, 4]:
            m_word = "минуты"
        else:
            m_word = "минут"

    # Склонение часов
    if 11 <= hours % 100 <= 14:
        h_word = "часов"
    else:
        last_h = hours % 10
        if last_h == 1:
            h_word = "час"
        elif last_h in [2, 3, 4]:
            h_word = "часа"
        else:
            h_word = "часов"

    phrase = f"В КостанАе {hours} {h_word} {minutes} {m_word}."
    return phrase

if __name__ == '__main__':
    print("📢 Идеальная эфирная фраза:")
    print(get_time_phrase())
