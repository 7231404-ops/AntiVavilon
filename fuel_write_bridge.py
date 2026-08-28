import math
import sqlite3
import threading
import time
from uuid import uuid4

from telebot import types


_PENDING = {}
_LOCK = threading.Lock()
TTL_SECONDS = 600

BUTTONS = {
    "➕ Приход ГСМ": "receipt",
    "➖ Выдача ГСМ": "issue",
    "🔁 Перемещение ГСМ": "transfer",
}


def _clean(value, name):
    value = value.strip()
    if not value:
        raise ValueError(f"Не заполнено поле: {name}")
    if len(value) > 120:
        raise ValueError(f"Слишком длинное поле: {name}")
    return value


def _liters(value):
    number = float(value.strip().replace(",", "."))
    if not math.isfinite(number) or number <= 0:
        raise ValueError("Количество должно быть больше нуля")
    return number


def _parse(message, kind):
    payload = message.text.partition(" ")[2].strip()
    parts = [part.strip() for part in payload.split("|")]

    if kind in ("receipt", "issue"):
        if len(parts) != 4:
            raise ValueError(
                "Формат: топливо | литры | локация | документ"
            )
        fuel, liters, location, document = parts
        return {
            "kind": kind,
            "fuel": _clean(fuel, "топливо"),
            "liters": _liters(liters),
            "location": _clean(location, "локация"),
            "document": _clean(document, "документ"),
        }

    if len(parts) != 5:
        raise ValueError(
            "Формат: топливо | литры | откуда | куда | документ"
        )

    fuel, liters, source, destination, document = parts
    source = _clean(source, "исходная локация")
    destination = _clean(destination, "конечная локация")

    if source.casefold() == destination.casefold():
        raise ValueError("Исходная и конечная локации совпадают")

    return {
        "kind": "transfer",
        "fuel": _clean(fuel, "топливо"),
        "liters": _liters(liters),
        "source": source,
        "destination": destination,
        "document": _clean(document, "документ"),
    }


def _preview(operation):
    names = {
        "receipt": "➕ ПРИХОД ГСМ",
        "issue": "➖ ВЫДАЧА ГСМ",
        "transfer": "🔁 ПЕРЕМЕЩЕНИЕ ГСМ",
    }

    lines = [
        names[operation["kind"]],
        "────────────────────────",
        f"Топливо: {operation['fuel']}",
        f"Объём: {operation['liters']:,.2f} л",
    ]

    if operation["kind"] == "transfer":
        lines.extend([
            f"Откуда: {operation['source']}",
            f"Куда: {operation['destination']}",
        ])
    else:
        lines.append(f"Локация: {operation['location']}")

    lines.extend([
        f"Документ: {operation['document']}",
        "",
        "Подтвердить операцию?",
    ])
    return "\n".join(lines)


def _execute(db_path, operation, operator):
    operation_id = str(uuid4())

    with sqlite3.connect(db_path, timeout=15) as conn:
        conn.execute("PRAGMA foreign_keys = ON")
        conn.execute("BEGIN IMMEDIATE")

        common = (
            operation_id,
            operation["fuel"],
            operation["document"],
            operator,
        )

        if operation["kind"] == "receipt":
            conn.execute("""
                INSERT INTO gsm_movements (
                    operation_id, movement_type, fuel_type,
                    quantity_liters, location, document_no,
                    operator_name, notes
                )
                VALUES (?, 'RECEIPT', ?, ?, ?, ?, ?, ?)
            """, (
                common[0], common[1], operation["liters"],
                operation["location"], common[2], common[3],
                "Подтверждено через Telegram",
            ))

        elif operation["kind"] == "issue":
            conn.execute("""
                INSERT INTO gsm_movements (
                    operation_id, movement_type, fuel_type,
                    quantity_liters, location, document_no,
                    operator_name, notes
                )
                VALUES (?, 'ISSUE', ?, ?, ?, ?, ?, ?)
            """, (
                common[0], common[1], -operation["liters"],
                operation["location"], common[2], common[3],
                "Подтверждено через Telegram",
            ))

        else:
            conn.execute("""
                INSERT INTO gsm_movements (
                    operation_id, movement_type, fuel_type,
                    quantity_liters, location, document_no,
                    operator_name, notes
                )
                VALUES (?, 'TRANSFER_OUT', ?, ?, ?, ?, ?, ?)
            """, (
                common[0], common[1], -operation["liters"],
                operation["source"], common[2], common[3],
                f"Перемещение в {operation['destination']}",
            ))
            conn.execute("""
                INSERT INTO gsm_movements (
                    operation_id, movement_type, fuel_type,
                    quantity_liters, location, document_no,
                    operator_name, notes
                )
                VALUES (?, 'TRANSFER_IN', ?, ?, ?, ?, ?, ?)
            """, (
                common[0], common[1], operation["liters"],
                operation["destination"], common[2], common[3],
                f"Перемещение из {operation['source']}",
            ))

        conn.commit()

    return operation_id


def register_fuel_write_handlers(
    bot,
    db_path,
    is_authorized_operator,
    is_duplicate_message,
):
    def show_help(message):
        if not is_authorized_operator(message):
            return

        key = message.text.strip().rstrip(" ;")
        kind = BUTTONS.get(key)

        examples = {
            "receipt": (
                "/fuel_receipt ДТ летнее | 1000 | "
                "Основной склад | ПН-001"
            ),
            "issue": (
                "/fuel_issue ДТ летнее | 250 | "
                "Основной склад | РН-001"
            ),
            "transfer": (
                "/fuel_transfer ДТ летнее | 500 | "
                "Основной склад | Резервный склад | ПМ-001"
            ),
        }

        bot.send_message(
            message.chat.id,
            "Введите операцию одной строкой:\n\n" + examples[kind],
        )

    def prepare(message, kind):
        if is_duplicate_message(message):
            return
        if not is_authorized_operator(message):
            return

        try:
            operation = _parse(message, kind)
        except (ValueError, TypeError) as error:
            bot.send_message(message.chat.id, f"🔴 {error}")
            return

        token = uuid4().hex[:20]
        operation["chat_id"] = message.chat.id
        operation["user_id"] = message.from_user.id
        operation["created"] = time.time()

        with _LOCK:
            _PENDING[token] = operation

        markup = types.InlineKeyboardMarkup()
        markup.row(
            types.InlineKeyboardButton(
                "✅ Подтвердить",
                callback_data=f"gsm:ok:{token}",
            ),
            types.InlineKeyboardButton(
                "❌ Отмена",
                callback_data=f"gsm:no:{token}",
            ),
        )

        bot.send_message(
            message.chat.id,
            _preview(operation),
            reply_markup=markup,
        )

    def confirm(call):
        if not call.data or not call.data.startswith("gsm:"):
            return
        if not call.message or not is_authorized_operator(call.message):
            return

        _, action, token = call.data.split(":", 2)

        with _LOCK:
            operation = _PENDING.pop(token, None)

        if not operation:
            bot.answer_callback_query(
                call.id,
                "Операция уже обработана или устарела",
                show_alert=True,
            )
            return

        if (
            operation["chat_id"] != call.message.chat.id
            or operation["user_id"] != call.from_user.id
            or time.time() - operation["created"] > TTL_SECONDS
        ):
            bot.answer_callback_query(
                call.id,
                "Подтверждение недействительно",
                show_alert=True,
            )
            return

        if action == "no":
            bot.edit_message_text(
                "⚪ Операция отменена",
                call.message.chat.id,
                call.message.message_id,
            )
            bot.answer_callback_query(call.id)
            return

        operator = (
            call.from_user.full_name
            or call.from_user.username
            or str(call.from_user.id)
        )

        try:
            operation_id = _execute(db_path, operation, operator)
        except sqlite3.IntegrityError as error:
            message = str(error)
            if "Недостаточный остаток ГСМ" in message:
                message = "недостаточный остаток ГСМ"
            bot.edit_message_text(
                f"🔴 Операция отклонена: {message}",
                call.message.chat.id,
                call.message.message_id,
            )
            bot.answer_callback_query(call.id)
            return
        except sqlite3.Error as error:
            bot.edit_message_text(
                f"🔴 Ошибка SQLite: {error}",
                call.message.chat.id,
                call.message.message_id,
            )
            bot.answer_callback_query(call.id)
            return

        bot.edit_message_text(
            "✅ Операция зарегистрирована\n"
            f"ID: {operation_id}\n"
            f"Топливо: {operation['fuel']}\n"
            f"Объём: {operation['liters']:,.2f} л",
            call.message.chat.id,
            call.message.message_id,
        )
        bot.answer_callback_query(call.id, "Операция проведена")

    bot.register_message_handler(
        show_help,
        func=lambda message: (
            bool(message.text)
            and message.text.strip().rstrip(" ;") in BUTTONS
        ),
    )
    bot.register_message_handler(
        lambda message: prepare(message, "receipt"),
        commands=["fuel_receipt"],
    )
    bot.register_message_handler(
        lambda message: prepare(message, "issue"),
        commands=["fuel_issue"],
    )
    bot.register_message_handler(
        lambda message: prepare(message, "transfer"),
        commands=["fuel_transfer"],
    )
    bot.register_callback_query_handler(
        confirm,
        func=lambda call: (
            bool(call.data) and call.data.startswith("gsm:")
        ),
    )
