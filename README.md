# Портфолио художника

Курсовая работа по серверной разработке. Вариант 09, заявленная оценка — 5.

Веб-сервис для просмотра художественных работ и отправки запросов о покупке.

## Технологии

Python 3.12.16, Django 5.2.20, Django REST Framework 3.18.3, SQLite.
Зависимости перечислены в `requirements.txt`.

## Локальный запуск

Из корня репозитория на чистой базе:

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py loaddata demo_data
python manage.py create_demo_users
python manage.py populate_history --auto
python manage.py runserver
```

Фикстура содержит 4 техники и 12 работ. Повторная загрузка фикстуры может перезаписать изменённые демонстрационные записи.

## Демонстрационные пользователи

| Логин   | Пароль         | Роль              |
| ------- | -------------- | ----------------- |
| anna    | AnnaDemo123    | Пользователь      |
| boris   | BorisDemo123   | Пользователь      |
| manager | ManagerDemo123 | Менеджер каталога |
| admin   | AdminDemo123   | Администратор     |

Пароли предназначены для локального учебного запуска.

- Каталог: http://127.0.0.1:8000/api/artworks/
- Техники: http://127.0.0.1:8000/api/techniques/
- Вход в API: http://127.0.0.1:8000/api-auth/login/?next=/api/inquiries/
- Админка: http://127.0.0.1:8000/admin/

## Примеры запросов

Войдите под пользователем anna. В Browsable API откройте `/api/inquiries/`, выберите Raw data и application/json.

Успешный запрос: `POST /api/inquiries/`.

```json
{ "artwork": 7, "message": "Хочу приобрести эту работу." }
```

Ожидаемый ответ — HTTP 201 Created. Пример:

```json
{
  "id": 1,
  "artwork": 7,
  "message": "Хочу приобрести эту работу.",
  "created_at": "2026-12-20T13:07:21.585819+03:00"
}
```

Идентификатор и дата зависят от состояния базы.

Нарушение бизнес-правила: `POST /api/inquiries/`.

```json
{ "artwork": 5, "message": "Хочу приобрести эту работу." }
```

Ожидаемый ответ — HTTP 400 Bad Request.

```json
{ "artwork": ["Эта работа не выставлена на продажу."] }
```

Запись не создаётся.

## Проверка пунктов задания

Все адреса API указаны относительно http://127.0.0.1:8000.

| Пункт | Как проверить                                                                                                                                                                                                                       |
| ----- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| 1.1   | `python manage.py showmigrations portfolio`; проверить техники, работы и запросы в админке.                                                                                                                                         |
| 1.2   | Без входа: GET /api/artworks/, GET /api/artworks/7/ — 200; GET /api/artworks/99999/ — 404; POST каталога — 403.                                                                                                                     |
| 1.3   | Создать запросы под anna и boris; GET /api/inquiries/ возвращает только свои записи. DELETE /api/inquiries/{id}/ для своей записи — 204, для чужой — 404. Без входа — 403.                                                          |
| 2.1   | Повторить два примера выше.                                                                                                                                                                                                         |
| 2.2   | `python manage.py test portfolio.tests.test_inquiries_api`                                                                                                                                                                          |
| 3     | GET /api/artworks/?page=1 и GET /api/artworks/?page=2 — 10 и 2 работы на исходных данных.                                                                                                                                           |
| 4     | Выполнить запросы из раздела «Фильтры каталога».                                                                                                                                                                                    |
| 5     | GET /api/artworks/?search=пейзаж                                                                                                                                                                                                    |
| 6     | GET /api/artworks/for-sale/ — только продаваемые работы.                                                                                                                                                                            |
| 7     | Войти в админку под manager, изменить цену продаваемой работы и открыть её историю.                                                                                                                                                 |
| 8     | В админке: Работы → Экспорт → Полный каталог → XLSX. Сравнить данные с каталогом. При пустой выборке проверить файл с заголовками.                                                                                                  |
| 9     | Под manager открыть список работ: проверить столбцы и количество запросов, поиск по названию, фильтры, группировку полей и связанные запросы в карточке.                                                                            |
| 10    | Индивидуальная защита.                                                                                                                                                                                                              |
| 11    | Выполнить два ORM-запроса, приведённых ниже.                                                                                                                                                                                        |
| 12    | `python manage.py test portfolio.tests.test_business_rules portfolio.tests.test_inquiries_api` — проверки года, цены и запрета покупки коллекционных работ.                                                                         |
| 13    | GET /api/artworks/for-sale/; POST /api/artworks/7/create-inquiries/ с телом `{"message":"Хочу приобрести эту работу."}` под anna — 201; аналогичный POST для работы 5 — 400. Без входа оба способа создания запроса возвращают 403. |
| 14    | Под manager выгрузить XLSX: Работы → Экспорт → Прайс-лист (только продаваемые работы); Запросы о покупке → Экспорт (запросы за последние 30 дней).                                                                                  |
| 15    | Запустить линтер указанной ниже командой.                                                                                                                                                                                           |
| 16    | Выполнить инструкции локального запуска и запуска в Docker.                                                                                                                                                                         |
| 17    | Выполнить четыре запроса из раздела «Четыре способа фильтрации».                                                                                                                                                                    |

### Фильтры каталога

```text
GET /api/artworks/?technique=2
GET /api/artworks/?year=2025
GET /api/artworks/?price_max=50000
GET /api/artworks/?framed=true
GET /api/artworks/?for_sale=true
GET /api/artworks/?technique=2&framed=true
GET /api/artworks/?technique=99999
```

Последний запрос возвращает HTTP 200 и пустой список results.

### Сложные ORM-запросы

Выполнить `python manage.py shell`, затем:

```python
from portfolio.queries import new_or_framed_in_technique, affordable_or_new_for_sale

list(new_or_framed_in_technique(2).values("title", "year", "framed", "for_sale"))
list(affordable_or_new_for_sale(5000).values("title", "year", "price", "framed", "for_sale"))
```

Первый запрос возвращает новые или оформленные в раму работы техники 2, выставленные на продажу; второй — недорогие (до 5000 включительно) или новые продаваемые работы без рамы. Новыми считаются работы текущего года.

### Четыре способа фильтрации

| Способ                          | Запрос и результат                                                          |
| ------------------------------- | --------------------------------------------------------------------------- |
| Именованный аргумент пути       | GET /api/techniques/2/artworks/ — работы техники 2.                         |
| DjangoFilterBackend и FilterSet | GET /api/artworks/?technique=2&framed=true — работы техники 2 в раме.       |
| request.query_params            | GET /api/artworks/for-sale/?year_min=2025 — продаваемые работы с 2025 года. |
| request.user                    | GET /api/inquiries/ — только запросы вошедшего пользователя.                |

## Тесты и линтер

```bash
python manage.py test
python -m pylint config portfolio manage.py
```

Pylint с плагином pylint-django проверяет config, portfolio (в том числе тесты) и manage.py. Конфигурация находится в `.pylintrc`.

## Запуск в Docker

Необходимо установить Docker с Docker Compose. Если локальный сервер запущен на порту 8000, остановите его перед запуском контейнера.

```bash
docker compose up --build -d
docker compose ps
docker compose exec web python manage.py test
```

Миграции применяются автоматически; при первой инициализации загружаются демонстрационные данные и создаются пользователи. Адреса и данные для входа такие же, как при локальном запуске.

Миграции вручную:

```bash
docker compose exec web python manage.py migrate
```

Остановка:

```bash
docker compose down
```

Данные сохраняются в томе db_data. Команда `docker compose down -v` удаляет том вместе с данными.
