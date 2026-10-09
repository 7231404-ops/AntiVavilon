# CITADEL A18
## CISO Security Brief

### Executive Statement

Citadel A18 реализует суверенную модель обработки данных для Enterprise-проектов Microsoft Copilot и Azure OpenAI.

Архитектура направлена на минимизацию рисков трансграничной передачи персональных данных граждан Республики Казахстан.

---

## Security Objective

Предоставить бизнесу доступ к возможностям LLM без передачи исходных ПДн во внешний AI-контур.

---

## Threat Model

### Основные риски

- утечка персональных данных;
- неконтролируемая трансграничная передача;
- отсутствие аудита обработки;
- компрометация идентификаторов клиентов;
- нарушение внутренних политик ИБ.

---

## Security Controls

### Data Discovery

Автоматическое обнаружение:

- ИИН;
- ФИО;
- банковских реквизитов;
- договоров;
- клиентских идентификаторов.

### Tokenization Layer

- обратимая токенизация;
- криптографическая защита;
- локальная карта соответствия.

### Key Management

- HSM/KMS в контуре заказчика;
- отсутствие передачи ключей во внешний контур;
- локальный контроль жизненного цикла ключей.

---

## Data Flow

### Внутри РК

CRM → Citadel A18 → De-identification → Tokenization

### Внешний инференс

Tokenized Context → Azure OpenAI

### Возврат результата

Azure OpenAI → Citadel A18 → Re-identification → Пользователь

---

## Audit Evidence

Фиксируются:

- время обработки;
- идентификатор операции;
- примененные политики;
- результат токенизации;
- действия реидентификации.

---

## Microsoft Security Alignment

Совместимо с:

- Microsoft Purview
- DLP
- Microsoft Defender
- Microsoft Information Protection
- Microsoft Entra ID

---

## Regulatory Position

Исходные персональные данные и криптографические ключи остаются в периметре Республики Казахстан.

Трансгранично передается только обезличенный контекст.

---

## Conclusion

Citadel A18 снижает риск внедрения корпоративного GenAI и упрощает прохождение Security Review для проектов Microsoft Copilot и Azure OpenAI.

Архитектура: С. П. Давыдов

Target: Enterprise Kazakhstan
