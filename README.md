# Система управления библиотекой

REST API для библиотеки: книги, авторы, жанры, избранное и уведомления на почту.

Тестовое задание. Стек: Python 3.12, Django, Django REST Framework, PostgreSQL, Redis, Celery, JWT, Docker.

## Возможности

- регистрация, вход и выход по JWT
- создание, просмотр, изменение и удаление авторов и книг
- фильтры, поиск и сортировка книг
- избранные книги пользователя
- ежедневные письма о новых книгах и о юбилеях книг (5, 10 и 20 лет)
- документация Swagger

## Установка

Нужны Git и Docker с Docker Compose.

1. Склонировать репозиторий:

```bash
git clone https://github.com/edik232323/library-api.git
cd library-api
```

2. Создать файл `.env` из примера:

```bash
cp .env.example .env
```

В `.env` нужно поменять `SECRET_KEY` на длинную случайную строку (от 32 символов) и `POSTGRES_PASSWORD`.

3. Запустить проект:

```bash
docker compose up -d --build
```

Миграции применяются сами при запуске.

4. Загрузить жанры и создать администратора:

```bash
docker compose exec web python manage.py loaddata genres
docker compose exec web python manage.py createsuperuser
```

Жанры загружаются один раз, в пустую базу.

После запуска доступны:

| Адрес | Что там |
|---|---|
| http://localhost:8000/api/v1/docs/ | Swagger |
| http://localhost:8000/api/v1/schema/ | Схема OpenAPI, её можно импортировать в Postman |
| http://localhost:8000/admin/ | Админка |

## Переменные окружения

| Переменная | Описание |
|---|---|
| `SECRET_KEY` | Секретный ключ Django, обязательная |
| `DEBUG` | Режим отладки, `True` или `False` |
| `ALLOWED_HOSTS` | Разрешённые хосты через запятую |
| `POSTGRES_DB`, `POSTGRES_USER`, `POSTGRES_PASSWORD` | База данных |
| `POSTGRES_HOST`, `POSTGRES_PORT` | Адрес базы данных |
| `REDIS_URL` | Redis для счётчиков запросов |
| `CELERY_BROKER_URL` | Redis для очереди Celery |
| `EMAIL_BACKEND` | По умолчанию письма выводятся в лог. Для настоящей отправки: `django.core.mail.backends.smtp.EmailBackend` |
| `EMAIL_HOST`, `EMAIL_PORT`, `EMAIL_HOST_USER`, `EMAIL_HOST_PASSWORD` | Почтовый сервер |
| `DEFAULT_FROM_EMAIL` | Адрес отправителя |

## API

Все адреса начинаются с `/api/v1/`.

| Метод | Адрес | Описание |
|---|---|---|
| POST | `auth/register/` | Регистрация |
| POST | `auth/login/` | Вход, возвращает `access` и `refresh` |
| POST | `auth/refresh/` | Новая пара токенов |
| POST | `auth/logout/` | Выход |
| GET, POST | `authors/` | Список и создание авторов |
| GET, PUT, PATCH, DELETE | `authors/{id}/` | Один автор |
| GET, POST | `books/` | Список и создание книг |
| GET, PUT, PATCH, DELETE | `books/{id}/` | Одна книга |
| GET | `genres/`, `genres/{id}/` | Жанры |
| GET, POST, DELETE | `favorites/` | Список, добавление и очистка избранного |
| DELETE | `favorites/{book_id}/` | Убрать книгу из избранного |

Для запросов с авторизацией нужен заголовок `Authorization: Bearer <access>`. В Swagger токен вводится через кнопку Authorize.

### Фильтры, поиск и сортировка книг

| Параметр | Пример |
|---|---|
| Авторы | `?authors=1&authors=2` |
| Жанры | `?genres=1&genres=3` |
| Дата публикации | `?published_after=1950-01-01&published_before=1960-12-31` |
| Поиск по названию и фамилии автора | `?search=айтматов` |
| Сортировка | `?ordering=publication_date`, `author`, `genre`, по убыванию с минусом: `-author` |
| Страница | `?page=2` |

### Примеры запросов

Вход:

```http
POST /api/v1/auth/login/
Content-Type: application/json

{"username": "reader", "password": "StrongPass123"}
```

Создание книги, авторы и жанры передаются списками id:

```http
POST /api/v1/books/
Authorization: Bearer <access>
Content-Type: application/json

{
  "title": "Белый пароход",
  "summary": "Повесть о мальчике с Иссык-Куля",
  "isbn": "9785170000012",
  "authors": [1],
  "genres": [4, 7],
  "publication_date": "1970-01-01"
}
```

Добавление в избранное:

```http
POST /api/v1/favorites/
Authorization: Bearer <access>
Content-Type: application/json

{"book": 1}
```

## Периодические задачи

Задачи запускает Celery Beat, выполняет Celery Worker. Время по Бишкеку.

| Время | Задача |
|---|---|
| 09:00 | Письмо со списком книг, добавленных за последние 24 часа |
| 09:05 | Письмо о книгах, которым сегодня 5, 10 или 20 лет |

Запустить задачи вручную:

```bash
docker compose exec web python manage.py shell -c "from notifications.tasks import send_new_books; send_new_books.delay()"
docker compose exec web python manage.py shell -c "from notifications.tasks import send_anniversary_books; send_anniversary_books.delay()"
docker compose logs worker
```

## Деплой

Проект готов к запуску на Render: сервисы описаны в `render.yaml`. В Render нужно выбрать New → Blueprint, подключить репозиторий и указать email и пароль администратора. Миграции, жанры и администратор создаются при запуске скриптом `start.sh`.

На бесплатном тарифе сервис засыпает через 15 минут без запросов. Первый запрос после этого выполняется около минуты, а периодические задачи запускаются, только если сервис в это время не спит.

## Тесты

```bash
docker compose exec web pytest
```

## ER-диаграмма

```mermaid
erDiagram
    BOOK ||--o{ FAVORITE : ""
    BOOK ||--|{ BOOK_AUTHORS : ""
    BOOK ||--|{ BOOK_GENRES : ""
    FAVORITE }o--|| USER : ""
    BOOK_AUTHORS }o--|| AUTHOR : ""
    BOOK_GENRES }o--|| GENRE : ""

    USER {
        bigint id PK
        varchar username UK
        varchar email UK
        varchar password
        boolean is_active
    }
    AUTHOR {
        bigint id PK
        varchar first_name
        varchar last_name
        text biography
        date date_of_birth
        date date_of_death "может быть пустой"
    }
    GENRE {
        bigint id PK
        varchar name UK
    }
    BOOK {
        bigint id PK
        varchar title
        text summary
        varchar isbn UK
        date publication_date
        timestamp created_at
    }
    BOOK_AUTHORS {
        bigint id PK
        bigint book_id FK
        bigint author_id FK
    }
    BOOK_GENRES {
        bigint id PK
        bigint book_id FK
        bigint genre_id FK
    }
    FAVORITE {
        bigint id PK
        bigint user_id FK
        bigint book_id FK
        timestamp created_at
    }
```

Пара `user_id` и `book_id` в избранном уникальна.

## Принятые решения

- Смотреть книги, авторов и жанры могут все. Создавать, менять и удалять может любой вошедший пользователь, роли в задании не описаны.
- У книги может быть несколько жанров, поэтому поле называется `genres`. Жанры добавляются в админке, через API их можно только смотреть.
- ISBN передаётся без дефисов, 10 или 13 символов. Контрольная цифра не проверяется.
- Автора, у которого есть книги, удалить нельзя, API вернёт 409.
- При сортировке по автору и жанру берётся первый по алфавиту автор или жанр книги.
- Уведомления получают все активные пользователи с email.
- Юбилей книги, вышедшей 29 февраля, в невисокосный год отмечается 28 февраля.
- `access` действует 15 минут, `refresh` 7 дней. После выхода `refresh` больше не работает, а `access` действует до конца своего срока.
- Вход и регистрация ограничены 5 запросами в минуту с одного IP.
