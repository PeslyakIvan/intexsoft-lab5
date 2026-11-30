# Задача 22: SQL-миграции учебного сервиса «Очередь в деканат»

**Студент:** Песляк И. В.

## Постановка

Две ветки добавляют миграции, затрагивающие таблицу `queue` по-разному
(столбцы, ограничения, индексы). Нужно смоделировать конфликт при слиянии,
осмысленно его разрешить и опубликовать репозиторий на GitHub.

## Структура репозитория

```
migrations/
  001_create_queue.sql   — создание базовой таблицы очереди
  002_alter_queue.sql    — изменения схемы (столбцы, индекс)
run_migrations.py        — применение миграций к SQLite
README.md                — этот отчёт
```

## Ветки

- `main` — базовая схема таблицы `queue`.
- `add-priority` — добавляет столбец `priority` и индекс по приоритету/дате.
- `add-room` — добавляет столбец `room` (кабинет приёма).

## Сценарий конфликта

1. На `main` создан начальный коммит с `001_create_queue.sql` и пустым `002_alter_queue.sql`.

2. Ветка `add-priority`:
   ```bash
   git checkout -b add-priority
   # правим 002_alter_queue.sql
   git add migrations/002_alter_queue.sql
   git commit -m "столбец priority и индекс"
   ```

3. Ветка `add-room` (от `main`):
   ```bash
   git checkout main
   git checkout -b add-room
   # правим ТУ ЖЕ строку в 002_alter_queue.sql — добавляем столбец room
   git add migrations/002_alter_queue.sql
   git commit -m " столбец room"
   ```

4. Слияние `add-priority` в `main`, затем `add-room`:
   ```bash
   git checkout main
   git merge add-priority       # прошло чисто
   git merge add-room           # КОНФЛИКТ в 002_alter_queue.sql
   ```

### Фрагмент конфликтных маркеров

```sql
<<<<<<< HEAD
ALTER TABLE queue ADD COLUMN priority INTEGER NOT NULL DEFAULT 0;

CREATE INDEX idx_queue_priority_created
    ON queue (priority DESC, created_at ASC);
=======
ALTER TABLE queue ADD COLUMN room TEXT NOT NULL DEFAULT '101';
>>>>>>> add-room
```

## Как разрешили

Обе миграции логически независимы, поэтому **сохранили оба столбца** и индекс.
Итоговый `002_alter_queue.sql`:

```sql
ALTER TABLE queue ADD COLUMN priority INTEGER NOT NULL DEFAULT 0;

ALTER TABLE queue ADD COLUMN room TEXT NOT NULL DEFAULT '101';

CREATE INDEX idx_queue_priority_created
    ON queue (priority DESC, created_at ASC);
```

Фиксация:

```bash
git add migrations/002_alter_queue.sql
git commit -m "merge: разрешён конфликт в 002_alter_queue (оставлены priority и room)"
```

## Выбор схемы

Итоговая таблица `queue`:

| Поле        | Тип     | Ограничения                | Назначение                         |
|-------------|---------|----------------------------|------------------------------------|
| id          | INTEGER | PK AUTOINCREMENT           | Идентификатор записи               |
| student_name| TEXT    | NOT NULL                   | ФИО студента                       |
| reason      | TEXT    | NOT NULL                   | Причина обращения                  |
| created_at  | TEXT    | NOT NULL, DEFAULT now      | Время постановки в очередь         |
| priority    | INTEGER | NOT NULL, DEFAULT 0        | Приоритет (больше — важнее)        |
| room        | TEXT    | NOT NULL, DEFAULT '101'    | Кабинет приёма                     |

Индекс `idx_queue_priority_created` ускоряет выборку «самые приоритетные и давно стоящие».

Обоснование: `priority` и `room` не противоречат друг другу — это разные атрибуты
записи в очереди, поэтому в конфликте сохранили оба, а не выбирали один.

## Remote

```bash
git remote add origin https://github.com/PeslyakIvan/deanery-queue.git
git push -u origin main
git push origin add-priority add-room
```

## Проверка миграций

```bash
python run_migrations.py
python -c "import sqlite3; print(sqlite3.connect('deanery.db').execute('PRAGMA table_info(queue)').fetchall())"
```

Ожидаемо: столбцы `id, student_name, reason, created_at, priority, room`.

