# Gym Class Booking

Gym Class Booking — система запису на групові тренування у спортзалі. Коли учасники записуються через чат, тренеру доводиться вручну вести список і стежити, щоб кількість записів не перевищила кількість місць. У системі тренер публікує заняття та вказує кількість місць. Учасник переглядає розклад, записується на заняття або скасовує свій запис.

| Характеристика | Значення |
|---|---|
| **Author** | Венгринович Михайло, ІПЗ-31 |
| **Roles** | Member — учасник; Coach — тренер |
| **Main use case** | Book a Class — записатися на заняття |
| **Entity with a life cycle** | Booking — запис на заняття. Початковий стан: Confirmed. Можливі завершення: Cancelled (учасник скасував запис), Attended (відвідав заняття), NoShow (не прийшов). |
| **External system** | EmailService — надсилає учаснику підтвердження запису. |

## Labs

| Lab | What is in it | Page |
|---|---|---|
| 1 — Requirements | use case diagram; the specification of one use case | [docs/1-requirements](docs/1-requirements/README.md) |
| 2 — Structure and data | class diagram; ERD; how one maps to the other | [docs/2-structure](docs/2-structure/README.md) |
| 3 — Behavior | one sequence diagram; one state machine with its state-event table | [docs/3-behavior](docs/3-behavior/README.md) |
| 4 — Architecture | C4 model: system context and container views; one decision record | [docs/4-architecture](docs/4-architecture/README.md) |
| 5 — Build and check | the code of the main use case, and the code compared with the models | [docs/5-build](docs/5-build/README.md) |

How AI was used: [docs/ai-log.md](docs/ai-log.md).

## Business rules

| # | Rule |
|---|---|
| BR-1 | Кількість підтверджених записів на заняття не може перевищувати кількість місць. |
| BR-2 | Один учасник може мати не більше одного підтвердженого запису на те саме заняття. |
| BR-3 | Власник може скасувати Confirmed лише до початку заняття. Час скасування зберігається; повторне бронювання створює новий запис. |
| BR-4 | Від моменту завершення заняття його тренер може один раз відмітити Confirmed як Attended або NoShow. |
