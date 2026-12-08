# ЛР №2 — Структура та дані Gym Class Booking

«Бокс» — це вид тренування (**ClassType**). «Бокс у середу о 18:00 в залі №1» — одне конкретне заняття (**ClassSession**). Якщо восьмеро учасників записалися на нього, система зберігає **одне заняття й вісім записів Booking**.

## 1. Діаграма класів

```mermaid
classDiagram
    direction TB
    class Member {
        fullName
        email
    }
    class Coach {
        fullName
        email
        specialty
    }
    class ClassType {
        name
        durationMinutes
        difficulty
    }
    class ClassSession {
        startsAt
        capacity
        location
    }
    class Booking {
        createdAt
        cancelledAt
        BookingStatus status
    }
    class BookingStatus {
        <<enumeration>>
        Confirmed
        Cancelled
        Attended
        NoShow
    }
    ClassType "1" -- "0..*" ClassSession : describes
    Coach "1" -- "0..*" ClassSession : leads
    Member "1" -- "0..*" Booking : makes
    ClassSession "1" -- "0..*" Booking : receives
    Booking ..> BookingStatus
```

| Зв’язок | Як читати в обох напрямках |
|---|---|
| Вид тренування — заняття | Вид тренування може ще не мати занять або мати багато. Кожне заняття має рівно один вид. |
| Тренер — заняття | Тренер може вести від нуля до багатьох занять. Для кожного опублікованого заняття призначено одного тренера. |
| Учасник — запис | Учасник може не мати записів або мати багато. Кожен запис належить одному учаснику. |
| Заняття — запис | На заняття може ще ніхто не записатися або може бути багато записів. Кожен запис стосується одного заняття. |

**Статус належить запису, а не заняттю.** Новий запис має статус `Confirmed`. Якщо учасник скасував його — `Cancelled`. Після заняття тренер відмічає відвідування: `Attended` або `NoShow`. Скасування запису однієї людини не скасовує заняття для інших.

## 2. Діаграма бази даних (ERD)

```mermaid
erDiagram
    class_types ||--o{ class_sessions : describes
    coaches ||--o{ class_sessions : leads
    members ||--o{ bookings : makes
    class_sessions ||--o{ bookings : receives
    members {
        integer id PK
        text full_name
        text email
    }
    coaches {
        integer id PK
        text full_name
        text email
        text specialty
    }
    class_types {
        integer id PK
        text name
        integer duration_minutes
        text difficulty
    }
    class_sessions {
        integer id PK
        integer class_type_id FK
        integer coach_id FK
        datetime starts_at
        integer capacity
        text location
    }
    bookings {
        integer id PK
        integer member_id FK
        integer class_session_id FK
        datetime created_at
        datetime cancelled_at "nullable"
        text status
    }
```

## 3. Як класи перетворилися на таблиці

| Елемент моделі | У базі даних | Правило |
|---|---|---|
| П’ять предметних класів | `members`, `coaches`, `class_types`, `class_sessions`, `bookings` | Кожен клас стає таблицею. Первинний ключ `id` однозначно визначає її рядок. |
| ClassType → ClassSession | `class_sessions.class_type_id` | Багато занять мають один вид; обов’язковий зовнішній ключ зберігається на стороні занять. |
| Coach → ClassSession | `class_sessions.coach_id` | Обов’язковий зовнішній ключ указує на єдиного тренера цього заняття. |
| Member → Booking | `bookings.member_id` | Запис посилається на свого учасника. |
| ClassSession → Booking | `bookings.class_session_id` | Запис посилається на конкретне заняття. Разом два обов’язкові ключі у `bookings` пов’язують учасників і заняття; сам зв’язок має час створення і статус. |
| BookingStatus | `bookings.status` | Перелік задає допустимі значення одного поля. Під час реалізації їх можна обмежити через `CHECK`. |
| Кількість вільних місць до початку заняття | Окремого стовпця немає | Від місткості віднімаємо кількість записів цього заняття зі статусом `Confirmed`. |

**Що самі ключі не перевірять.** Для [Book a Class](../1-requirements/README.md) недостатньо знати, що учасник і заняття існують. Щоб виконати BR-1, операція запису має перевіряти залишок місць і створювати запис в одній транзакції з послідовною обробкою одночасних спроб на те саме заняття. Інакше двоє можуть зайняти останнє місце. Для BR-2 частковий унікальний індекс на пару `(member_id, class_session_id)` для рядків зі статусом `Confirmed` заборонить подвійний підтверджений запис, але дозволить записатися знову після скасування.

Час скасування (`cancelledAt` / `cancelled_at`) заповнюється лише при переході в `Cancelled`; в інших станах поле порожнє.
