#!/usr/bin/env python3

from enum import Enum
from pathlib import Path
import re
import sys


class Truth(Enum):
    FALSE = -1
    UNKNOWN = 0
    TRUE = 1

    def __str__(self):
        return {
            Truth.FALSE: "ЛОЖЬ",
            Truth.UNKNOWN: "НЕИЗВЕСТНО",
            Truth.TRUE: "ИСТИНА",
        }[self]


def rus_not(value):
    return {
        Truth.TRUE: Truth.FALSE,
        Truth.UNKNOWN: Truth.UNKNOWN,
        Truth.FALSE: Truth.TRUE,
    }[value]


def rus_and(left, right):
    return Truth(min(left.value, right.value))


def rus_or(left, right):
    return Truth(max(left.value, right.value))


def read_value(token, variables):
    constants = {
        "ИСТИНА": Truth.TRUE,
        "НЕИЗВЕСТНО": Truth.UNKNOWN,
        "ЛОЖЬ": Truth.FALSE,
    }

    normalized = token.upper()

    if normalized in constants:
        return constants[normalized]

    if token in variables:
        return variables[token]

    raise ValueError(f"Неизвестное значение: {token}")


def evaluate(expression, variables):
    parts = expression.split()

    if len(parts) == 1:
        return read_value(parts[0], variables)

    if len(parts) == 2 and parts[0].upper() == "НЕ":
        return rus_not(read_value(parts[1], variables))

    if len(parts) == 3:
        left = read_value(parts[0], variables)
        operator = parts[1].upper()
        right = read_value(parts[2], variables)

        if operator == "И":
            return rus_and(left, right)

        if operator == "ИЛИ":
            return rus_or(left, right)

    raise ValueError(f"Неподдерживаемое выражение: {expression}")


def validate_structure(source):
    open_line = None
    unknown_seen = False
    else_seen = False

    for line_number, raw_line in enumerate(source.splitlines(), 1):
        line = raw_line.split("#", 1)[0].strip()

        if not line:
            continue

        command = line.upper()

        if command.startswith("ЕСЛИ "):
            if open_line is not None:
                raise SyntaxError(
                    f"Строка {line_number}: вложенные ЕСЛИ пока не поддерживаются"
                )

            open_line = line_number
            unknown_seen = False
            else_seen = False
            continue

        if command == "ПРИ НЕИЗВЕСТНО":
            if open_line is None:
                raise SyntaxError(
                    f"Строка {line_number}: НЕИЗВЕСТНО без ЕСЛИ"
                )

            if unknown_seen or else_seen:
                raise SyntaxError(
                    f"Строка {line_number}: неверный порядок ветвей"
                )

            unknown_seen = True
            continue

        if command == "ИНАЧЕ":
            if open_line is None or else_seen:
                raise SyntaxError(
                    f"Строка {line_number}: неверная ветка ИНАЧЕ"
                )

            else_seen = True
            continue

        if command == "КОНЕЦ":
            if open_line is None:
                raise SyntaxError(
                    f"Строка {line_number}: КОНЕЦ без ЕСЛИ"
                )

            open_line = None

    if open_line is not None:
        raise SyntaxError(
            f"Строка {open_line}: для ЕСЛИ отсутствует КОНЕЦ"
        )


def execute(source):
    validate_structure(source)
    variables = {}
    branch_state = None
    branch_line = None
    active = True

    for line_number, raw_line in enumerate(source.splitlines(), 1):
        line = raw_line.split("#", 1)[0].strip()

        if not line:
            continue

        command = line.upper()

        if command.startswith("ЕСЛИ "):
            if branch_state is not None:
                raise SyntaxError(
                    f"Строка {line_number}: вложенные ЕСЛИ пока не поддерживаются"
                )

            expression = line[5:].strip()
            branch_state = evaluate(expression, variables)
            branch_line = line_number
            active = branch_state is Truth.TRUE
            continue

        if command == "ПРИ НЕИЗВЕСТНО":
            if branch_state is None:
                raise SyntaxError(
                    f"Строка {line_number}: НЕИЗВЕСТНО без ЕСЛИ"
                )

            active = branch_state is Truth.UNKNOWN
            continue

        if command == "ИНАЧЕ":
            if branch_state is None:
                raise SyntaxError(
                    f"Строка {line_number}: ИНАЧЕ без ЕСЛИ"
                )

            active = branch_state is Truth.FALSE
            continue

        if command == "КОНЕЦ":
            if branch_state is None:
                raise SyntaxError(
                    f"Строка {line_number}: КОНЕЦ без ЕСЛИ"
                )

            branch_state = None
            branch_line = None
            active = True
            continue

        if not active:
            continue

        if command.startswith("ПУСТЬ "):
            assignment = line[6:].strip()

            if "=" not in assignment:
                raise SyntaxError(
                    f"Строка {line_number}: отсутствует знак ="
                )

            name, expression = assignment.split("=", 1)
            name = name.strip()
            expression = expression.strip()

            if not re.fullmatch(
                r"[A-Za-zА-Яа-яЁё_][\w]*",
                name,
            ):
                raise SyntaxError(
                    f"Строка {line_number}: неверное имя {name!r}"
                )

            variables[name] = evaluate(expression, variables)
            continue

        # V020_PART2_END

        if command.startswith("ПЕЧАТЬ "):
            expression = line[7:].strip()
            print(evaluate(expression, variables))
            continue

        raise SyntaxError(
            f"Строка {line_number}: неизвестная команда: {line}"
        )

    if branch_state is not None:
        raise SyntaxError(
            f"Строка {branch_line}: для ЕСЛИ отсутствует КОНЕЦ"
        )

    # V020_PART3_END
    return variables

def main():
    if len(sys.argv) != 2:
        print("Использование: python3 interpreter.py программа.rt")
        return 2

    program = Path(sys.argv[1])

    if not program.is_file():
        print(f"Файл не найден: {program}", file=sys.stderr)
        return 2

    try:
        execute(program.read_text(encoding="utf-8"))
    except (SyntaxError, ValueError) as error:
        print(f"ОШИБКА RUS-T: {error}", file=sys.stderr)
        return 1

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
