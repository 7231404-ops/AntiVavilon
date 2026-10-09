# CITADEL A18
## Azure OpenAI Zero Data Leakage Gateway

### Architecture Overview

Citadel A18 обеспечивает безопасное разделение контура хранения персональных данных и контура AI-инференса.

---

## Logical Components

### Enterprise Systems

Источники данных:

- CRM
- ERP
- 1С
- ECM
- SharePoint
- Корпоративные документы

---

### Citadel A18 Gateway

Основной защитный контур.

Функции:

- обнаружение ПДн;
- классификация данных;
- деидентификация;
- токенизация;
- аудит операций;
- реидентификация результатов.

---

### Sovereign Key Vault

Локальный контур управления ключами.

Содержит:

- ключи токенизации;
- карту соответствия токенов;
- журналы аудита.

Никогда не покидает периметр заказчика.

---

### Azure OpenAI

Получает исключительно:

- обезличенный контекст;
- токены;
- инструкции пользователя.

Не получает:

- ИИН;
- ФИО;
- локальные идентификаторы;
- криптографические ключи.

---

## Processing Flow

### Step 1

Пользователь отправляет запрос.

### Step 2

Citadel A18 обнаруживает и маркирует ПДн.

### Step 3

Производится токенизация чувствительных данных.

### Step 4

В Azure OpenAI передается только очищенный контекст.

### Step 5

Ответ возвращается в Citadel A18.

### Step 6

Выполняется локальная реидентификация.

### Step 7

Пользователь получает итоговый результат.

---

## Security Boundaries

### Kazakhstan Sovereign Zone

- CRM
- ERP
- SharePoint
- Citadel A18
- Audit Logs
- Key Management

### External AI Zone

- Azure OpenAI
- Copilot Services
- LLM Inference

---

## Security Principles

### Principle 1

Data Minimization

### Principle 2

Least Exposure

### Principle 3

Local Key Ownership

### Principle 4

Auditability

### Principle 5

Zero Data Retention Ready

---

## Enterprise Benefits

- ускорение внедрения Copilot;
- снижение риска обработки ПДн;
- прозрачный аудит;
- совместимость с Purview;
- совместимость с DLP.

---

## Architecture Ownership

Citadel A18

Architecture Lead:
С. П. Давыдов

Target:
Enterprise Kazakhstan
