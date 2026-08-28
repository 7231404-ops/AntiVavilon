#!/bin/bash
while true; do
    # Основной бот
    if ! pgrep -f "telegram_core.py" > /dev/null; then
        echo "$(date) 🔴 Бот упал. Перезапуск..."
        nohup python telegram_core.py > bot.log 2>&1 &
    fi

    # API лайков
    if ! pgrep -f "like_api.py" > /dev/null; then
        echo "$(date) 🔴 API упал. Перезапуск..."
        nohup python like_api.py > api.log 2>&1 &
    fi

    # Автоответчик
    if ! pgrep -f "a18_auto_reply.py" > /dev/null; then
        echo "$(date) 🔴 Автоответчик упал. Перезапуск..."
        nohup python core/a18_auto_reply.py > storage/auto_reply.log 2>&1 &
    fi

    # Нейродиспетчер (если не запущен в tmux, запускаем)
    if ! pgrep -f "neuro_dispatcher.sh" > /dev/null; then
        echo "$(date) 🔴 Нейродиспетчер не запущен. Запускаем..."
        tmux kill-session -t neuro_dispatcher 2>/dev/null
        tmux new -s neuro_dispatcher -d "while true; do ./neuro_dispatcher.sh; sleep 14400; done"
    fi

    # Mind bot (если запущен отдельно)
    if pgrep -f "mind_bot.py" > /dev/null; then
        if ! pgrep -f "mind_bot.py" > /dev/null; then
            echo "$(date) 🔴 mind_bot упал. Перезапуск..."
            nohup python mind_bot.py > mind_bot.log 2>&1 &
        fi
    fi

    sleep 30
done
