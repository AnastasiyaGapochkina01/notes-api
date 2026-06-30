# notes-api

Простое API для заметок на FastAPI с MongoDB.

## Возможности

- Создание заметок.
- Получение списка заметок с фильтром по архиву и тегу.
- Получение заметки по ID.
- Обновление заметки.
- Удаление заметки.
- Проверка состояния сервиса через `/health`.

## Технологии

- Python 3.11+
- FastAPI
- Motor
- MongoDB
- Uvicorn

## Эндпоинты

- `GET /health`
- `POST /api/v1/notes`
- `GET /api/v1/notes`
- `GET /api/v1/notes/{note_id}`
- `PATCH /api/v1/notes/{note_id}`
- `DELETE /api/v1/notes/{note_id}`

## Формат заметки

Пример ответа:

```json
{
  "id": "66b8f2f3d1b2e3a4c5d6e7f8",
  "title": "Купить фильтр для воды",
  "content": "Проверить доставку и цены",
  "tags": ["home", "shopping"],
  "archived": false,
  "created_at": "2026-06-30T06:23:00Z",
  "updated_at": "2026-06-30T06:23:00Z"
}
```

## Локальный запуск

### 1. Поднять MongoDB

### 2. Создать виртуальное окружение и установить зависимости
```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### 3. Создать `.env`
```env
MONGO_URI=mongodb://localhost:27017
MONGO_DB=notesdb
MONGO_COLLECTION=notes
HOST=127.0.0.1
PORT=8000
```

### 4. Запустить приложение
```bash
uvicorn app.main:app --host 127.0.0.1 --port 8000
```
