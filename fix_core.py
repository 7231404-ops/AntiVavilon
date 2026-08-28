from pathlib import Path

p = Path("telegram_core.py")
s = p.read_text()

# --- FIX LOCK FUNCTION ---

start = s.index("def acquire_a18_lock():")
end = s.index("\n\n# Сетевой стабилизатор", start)

lock = r'''def acquire_a18_lock():
    """
    A18 singleton process lock.
    Lock is acquired once per process.
    """

    global A18_INSTANCE_LOCK

    lock_path = Path("runtime/a18-system-bot.lock")
    lock_path.parent.mkdir(parents=True, exist_ok=True)

    A18_INSTANCE_LOCK = open(lock_path, "w")

    try:
        fcntl.flock(
            A18_INSTANCE_LOCK.fileno(),
            fcntl.LOCK_EX | fcntl.LOCK_NB
        )

        A18_INSTANCE_LOCK.seek(0)
        A18_INSTANCE_LOCK.truncate()
        A18_INSTANCE_LOCK.write(str(os.getpid()))
        A18_INSTANCE_LOCK.flush()

        print(
            f"[A18] LOCK ACQUIRED PID={os.getpid()}",
            flush=True
        )

    except BlockingIOError:
        print(
            "[A18] ANOTHER INSTANCE ALREADY RUNNING",
            flush=True
        )
        raise SystemExit(1)
'''

s = s[:start] + lock + s[end:]


# --- FIX MAIN LOOP ---

old = '''while True:
    try:
        acquire_a18_lock()
        bot.polling(non_stop=True, skip_pending=True, timeout=60, long_polling_timeout=60)
    except Exception as e:
        print(f"[!] Сетевой сбой: {e}")
        time.sleep(5)
'''

new = '''acquire_a18_lock()

print("[A18] CORE STARTED", flush=True)
print(f"[A18] PID={os.getpid()}", flush=True)

while True:
    try:
        print("[A18] START POLLING", flush=True)

        bot.infinity_polling(
            skip_pending=True,
            timeout=60,
            long_polling_timeout=60
        )

    except KeyboardInterrupt:
        print("[A18] STOPPED BY USER", flush=True)
        break

    except Exception as e:
        print(
            f"[A18] POLLING ERROR: {e}",
            flush=True
        )

        time.sleep(5)
'''

if old not in s:
    raise SystemExit("MAIN LOOP NOT FOUND")

s = s.replace(old, new)

p.write_text(s)

print("telegram_core.py FIXED")
