# Off-site backup на телефоне: как Telegram заменил облако для автономного узла

### Введение: Телефон как сервер и проблема «выхода из строя»

Когда рабочий сервер развернут внутри Android-смартфона под управлением Termux, традиционные облачные решения для резервного копирования часто становятся источником проблем:
1. **Тяжелые SDK и клиенты:** Установка проприетарных CLI для Google Drive, AWS S3 или Dropbox в мобильном Linux нередко упирается в архитектурные ограничения, фоновый жор батареи и внезапные разрывы сессий.
2. **Платные подписки и блокировки:** Платные хранилища требуют привязки карт, постоянного биллинга и подвержены внезапным блокировкам аккаунтов.
3. **Безопасность:** Доверять сырые базы данных SQLite и конфигурационные ключи внешним публичным хранилищам без предварительного изолированного шифрования — недопустимо.

Перед автономным комплексом «AntiVavilon» стояла задача: **организовать гарантированное ночное резервное копирование ключевых баз данных и рабочего кода без внешних облачных серверов, с нулевой стоимостью инфраструктуры и автоматической доставкой в доверенное защищенное место.**

Решение оказалось предельно прагматичным: **Telegram Bot API в роли off-site хранилища**.

---

### Почему Telegram Bot API?

Telegram предоставляет бесплатный лимит на отправку файлов через Bot API размером до **50 МБ** на один документ. 

Для легковесного узла автоматизации:
* Полный дамп рабочей базы `SQLite` (сжатый через `gzip`) весит от 2 до 15 МБ.
* Исходный код проекта (скрипты автоматизации, демоны, шаблоны — 757 файлов) в архиве `.tar.gz` занимает менее 5 МБ.

Таким образом, два независимых зашифрованных архива идеально укладываются в лимиты Telegram, доставляются за 3-5 секунд по протоколу HTTPS и сохраняются в бесконечной хронологии закрытого чата с доступом только у владельца.

---

### Arxitektura: razdelyaj i vlastvuy

Oshibkoj bylo by pytatsya pakovat' vsyu rabochuyu direktoriyu tselikom v odin arxiv:
1. **Musor i vremennye fayly:** kashi `__pycache__`, demony, sokety IPC, logi i vremennye mp3-buffery radiostantsii razduvayut arxiv i sozdayut shum.
2. **Konkurentnaya zapis' v SQLite:** Esli prosto kopirovat' fayl `.db`, poka server ili radio-dvighkk pishet v nego tranzaktsiyu, na vykhode mozhno poluchit' bityi ili nekonsistentnyi obraz.
3. **Raznaya dinamika izmeneniy:** Kod menyaetsya pri kommitakh i dorabotkakh, a baza dannykh -- ezheminutno.

Poetomu sistema formiruet **dva nezavisimykh arxiva**:

#### 1. Snimok baz dannykh (Hot Snapshot)
Dlya predotvrashcheniya povrezhdeniy my iswolzemy vstroennuyu komandu safe online backup dvizhka SQLite:
``@bash
sqlite3 "$DB_PATH" ".backup '$BACKUP_COPY_PATH'"
```
Etot mekhanizm garanthruet atomarnyi, konsistentnyi srez sostoyaniya daghe pri vysokoy intensivnosti fonovykh tranzaktsiy. Zatem poluchennaya kopiya szhimaetsya cherez `gzip -9`.

#### 2. Arxiv kodovoy bazy (Clean Code Tarball)
Arxiv sobiraetsya strogo po belomu spisku katalogov: `scripts/`, `modules/`, `config/`, isklyuchaya binarnye artefakty, mediafayly i vremennye sokety:
```bash
tar --exclude='*.pyc' \
	--exclude='__pycache__' \
	--exclude='*.log' \
	-czf "$CODE_ARCHIVE"s -C "$PROJECT_ROOT" scripts modules config
```
Vykhod chistyi: legk�䁅��؁́�ͩ�������������ٕɥ���ͥɽم��夁���������(
---

### Архитектура: разделяй и властвуй

Ошибкой было бы пытаться паковать всю рабочую директорию целиком в один архив:
1. **Мусор и временные файлы:** Кэши `__pycache__`, сокеты IPC, логи и временные mp3-буферы радиостанции раздувают архив и создают шум.
2. **Конкурентная запись в SQLite:** Если просто копировать файл `.db`, пока сервер или радио-движок пишет в него транзакцию, на выходе можно получить битый или неконсистентный образ.
3. **Разная динамика изменений:** Код меняется при коммитах и доработках, а база данных — ежеминутно.

Поэтому система формирует **два независимых архива**:

#### 1. Снимок баз данных (Hot Snapshot)
Для предотвращения повреждений мы используем встроенную команду safe online backup движка SQLite:
```bash
sqlite3 "$DB_PATH" ".backup '$BACKUP_COPY_PATH'"
```
Этот механизм гарантирует атомарный, консистентный срез состояния даже при высокой интенсивности фоновых транзакций. Затем полученная копия сжимается через `gzip -9`.

#### 2. Архив кодовой базы (Clean Code Tarball)
Архив собирается строго по белому списку каталогов (`scripts/`, `modules/`, `config/`), исключая бинарные артефакты, медиафайлы и временные сокеты:
```bash
tar --exclude='*.pyc' \
    --exclude='__pycache__' \
    --exclude='*.log' \
    -czf "$CODE_ARCHIVE" -C "$PROJECT_ROOT" scripts modules config
```
В результате читатель получает предсказуемый набор: легкий архив с исходниками и верифицированный дамп базы.

---

### Реализация: отправка через чистый urllib без тяжелых зависимостей

В мобильном окружении Termux ставить тяжелые сторонние библиотеки (`requests`, `telebot`, `aiogram`) для простой утилиты бэкапа — избыточно и ненадежно. Достаточно возможностей стандартной библиотеки Python (`urllib.request`), собрав правильный заголовок `multipart/form-data` вручную:

```python
def send_document(token, chat_id, file_path, caption=""):
    boundary = f"----WebKitFormBoundary{uuid.uuid4().hex}"
    filename = os.path.basename(file_path)
    with open(file_path, "rb") as f:
        file_bytes = f.read()

    body = bytearray()
    body.extend(f"--{boundary}\r\nContent-Disposition: form-data; name=\"chat_id\"\r\n\r\n{chat_id}\r\n".encode())
    if caption:
        body.extend(f"--{boundary}\r\nContent-Disposition: form-data; name=\"caption\"\r\n\r\n{caption}\r\n".encode())
    body.extend(f"--{boundary}\r\nContent-Disposition: form-data; name=\"document\"; filename=\"{filename}\"\r\nContent-Type: application/octet-stream\r\n\r\n".encode())
    body.extend(file_bytes)
    body.extend(f"\r\n--{boundary}--\r\n".encode())

    req = urllib.request.Request(
        f"[https://api.telegram.org/bot](https://api.telegram.org/bot){token}/sendDocument",
        data=body,
        headers={"Content-Type": f"multipart/form-data; boundary={boundary}"}
    )
    with urllib.request.urlopen(req, timeout=60) as resp:
        return json.loads(resp.read().decode())
```

Скрипт читает токен и ID целевого чата из защищенного файла `config/.telegram.env` (`chmod 600`), формирует архивы и отправляет их с детальной подписью (контрольная сумма SHA256, объем и таймстамп).

#### Локальная ротация
Флэш-память смартфона ограничена. Чтобы диск не переполнялся копиями, после успешной отправки в чат запускается функция очистки, удерживающая на устройстве только последние **5 срезов**:
```bash
ls -1t ~/AntiVavilon/backups/db_*.tar.gz | tail -n +6 | xargs -r rm -f
```
История в Telegram сохраняется бессрочно, а локальное место остается свободным.

---

### Граничные случаи: что делать, если архив > 50 МБ?

Хотя сжатый дамп SQLite и кодовая база компактны, при росте медиа-контента или многомесячных аналитических таблиц лимит Bot API в 50 МБ может быть достигнут. Архитектура решает это двумя способами:

1. **Многотомный сплит через стандартный Unix split:**
```bash
split -b 45M "$BIG_ARCHIVE" "${BIG_ARCHIVE}.part_"
```
Скрипт по очереди отправляет части с префиксом `part_aa`, `part_ab`, а при восстановлении они склеиваются одной командой: `cat *.part_* > restore.tar.gz`.

2. **Гибридный шлюз (Cloudflare R2):**
Для тяжелых бинарных блобов Telegram выступает не хранилищем, а шиной оповещения: узел пушит архив в бесплатный бакет R2 (с нулевой стоимостью egress), а в Telegram отправляет только криптографический хэш SHA256 и преподписанную ссылку на скачивание.

---

### Автоматизация: почему именно 03:17 в cron?

В мобильной среде критически важно избегать «круглого» времени (03:00, 04:00):
* На мобильных ОС в ровные часы часто срабатывают системные фоновые сервисы Google Play, сброс кэшей и агрегаторы трафика.
* Сдвиг расписания на случайную минуту (например, `17` минут четвёртого) гарантирует минимальную нагрузку на процессор и радиомодуль.

Запись в cron узла:
```cron
17 3 * * * /data/data/com.termux/files/home/AntiVavilon/scripts/backup_to_telegram.py >> /data/data/com.termux/files/home/AntiVavilon/logs/backup.log 2>&1
```

---

### Итог: суверенный бэкап за 0 рублей

Связка Termux + SQLite `.backup` + Telegram Bot API доказала полную жизнеспособность в режиме 24/7:
* **Zero Cost:** Никаких ежемесячных счетов за S3 или VPS.
* **Zero Drift:** Базы копируются консистентно на лету без блокировки вещания.
* **Доступность из любой точки:** В случае физической гибели устройства свежий слепок системы разворачивается на новом смартфоне прямо из Telegram-чата за 10 минут.

Полный рабочий код скрипта бэкапа и шаблоны конфигураций доступны в репозитории проекта «AntiVavilon».
