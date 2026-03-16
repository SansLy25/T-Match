# Запуск

## Локальная разработка

Для локального запуска при разработке необходимо установить uv (пакетный менеджер), установить Python зависимости, создать .env и скопировать переменные окружения из .env.example (или README), при необходимости поменять их, убедиться, что запущен daemon Docker и запустить скрипт.

### Описание переменных окружений

Приложение читает переменные из .env в корен проекта.

### Postgres

- `POSTGRES_HOST` - хост базы данных PostgreSQL.
- `POSTGRES_PORT` - порт PostgreSQL.
- `POSTGRES_USER` - пользователь PostgreSQL.
- `POSTGRES_PASSWORD` - пароль PostgreSQL.
- `POSTGRES_DB` - имя базы данных.
- `POSTGRES_ECHO` - включает SQL-логирование SQLAlchemy (`true` / `false`), по умолчанию `false`.

### JWT

- `JWT_SECRET` - секрет для подписи access и refresh токенов.
- `JWT_ALGORITHM` - алгоритм подписи JWT, по умолчанию `HS256`.
- `ACCESS_TOKEN_EXPIRE_SECONDS` - время жизни access token в секундах.
- `REFRESH_TOKEN_EXPIRE_DAYS` - время жизни refresh token в днях.

### S3 / MinIO

- `MINIO_ENDPOINT` - внутренний S3 endpoint, который использует backend для работы с MinIO.
- `MINIO_ROOT_USER` - access key пользователя MinIO.
- `MINIO_ROOT_PASSWORD` - secret key пользователя MinIO.
- `MINIO_BUCKET` - bucket для хранения пользовательских файлов и сидовых аватаров.
- `MINIO_HOST` - публичный base URL MinIO, который используется при формировании presigned URL.
- `HOST_NAME` - базовый URL backend.

### ML

- `ML_SERVICE_URL` - базовый URL ML-сервиса.
- `ML_REGISTER_USER_PATH` - endpoint одиночной регистрации пользователя в ML, по умолчанию `/v2/users/register`.
- `ML_REGISTER_USERS_BATCH_PATH` - endpoint batch-регистрации пользователей в ML, по умолчанию `/v2/users/register/batch`.
- `ML_INGEST_PATH` - endpoint batch-загрузки транзакций в ML.
- `ML_RECOMMENDATIONS_PATH` - endpoint получения рекомендаций из ML.
- `ML_EVENTS_PATH` - endpoint отправки interaction-событий в ML.
- `ML_REQUEST_TIMEOUT_SECONDS` - timeout запросов в ML в секундах.
- `ML_PHOTO_BASE_URL` - базовый URL, который ML использует для построения ссылок на фото.

### Firebase

- `FIREBASE_CREDENTIALS_PATH` - путь до service account JSON для Firebase Admin SDK.
  По умолчанию используется относительный путь `fsm_creds.json`, который резолвится относительно директории `/Users/a1/PycharmProjects/prod-template-26/backend`.
  Если файл не найден, backend переключается на `NoOp`-реализацию push-уведомлений.


### Рекомендации и ограничения

- `RECOMMENDATIONS_FEED_SIZE` - сколько кандидатов максимум возвращается в одной ленте.
- `RECOMMENDATIONS_ML_TOP_K` - сколько кандидатов запрашивается у ML до пост-фильтрации.
- `REPORT_RESTRICTION_THRESHOLD` - число уникальных жалобщиков, после которого пользователь временно ограничивается.
- `REPORT_RESTRICTION_WINDOW_MINUTES` - временное окно для ограничения по жалобам.

### Demo users

- `SEED_DEMO_USERS_ON_STARTUP` - включает загрузку тестовых пользователей при старте приложения.
- `SEED_DEMO_USERS_COUNT` - сколько сидовых пользователей брать из `demo_users_data.json`.
- `SEED_DEMO_USERS_PASSWORD` - пароль для всех тестовых пользователей.
- `SEED_DEMO_USERS_REGISTER_IN_ML` - нужно ли после загрузки в БД отправлять тестовых пользователей в ML.
- `SEED_DEMO_USERS_ML_CONCURRENCY` - сколько batch-запросов в ML можно выполнять параллельно.
- `SEED_DEMO_USERS_ML_BATCH_SIZE` - размер одного batch-запроса при загрузке demo users в ML.

Пример минимального `.env` для локальной разработки:

```env
POSTGRES_PORT=5433
POSTGRES_USER=postgres
POSTGRES_PASSWORD=postgres
POSTGRES_DB=postgres

MINIO_ENDPOINT=http://localhost:9000
MINIO_ROOT_USER=minioadmin
MINIO_ROOT_PASSWORD=minioadmin
MINIO_BUCKET=files
MINIO_HOST=http://localhost:9000
HOST_NAME=http://localhost:8080

ML_SERVICE_URL=http://localhost:8000
```

> [!NOTE]
> Многие переменные имеют значения по умолчанию, поэтому их можно не указывать.

После этого запускаем скрипт:

```bash
cd backend
pip3 install uv
uv sync
cd ..
make dev
```
Скрипт сам поднимет зависимые сервисы в Docker (Minio, Postgres), и запустит сервер FastAPI с автоперезагрузкой.

**После этого Swagger будет доступен по** `http://localhost:8080/api/docs`

## Запуск в PRODе
Для запуска в проде и деплоя используется CI/CD (см раздел Тестирование для описания пайплайна). У нас мультиреп, поэтому CI/CD разделен по репозиториям, часть пайплайна выполняется в этом репозитории (до build), часть с деплоем в `infra`. Для деплой части CI/CD см. доку в репозитории `infra` (общий devOps репозиторий)

# Архитектура и файловая структура
### Структура репозитория

```text
.
├── backend/
│   ├── src/
│   │   ├── presentation/
│   │   │   └── api/             # API точка входа: роуты (контроллеры), схемы
│   │   ├── application/
│   │   │   ├── commands/        # write-сценарии: user; interaction; chat; recommendation
│   │   │   ├── queries/         # интерфейсы read-сценариев
│   │   │   └── interfaces/      # интерфейсы для: token; ML; S3; notifications; transactions
│   │   ├── domain/
│   │   │   ├── common/          # base entity; общие исключения; базовые value objects
│   │   │   ├── user/            # сущность пользователя; refresh token; transaction; user repository
│   │   │   ├── interaction/     # user actions; reports; matches; audit events; policy/services
│   │   │   ├── chat/            # chat; message; chat interfaces; chat exceptions
│   │   │   └── recommendation/  # viewed profile; recommendation interfaces
│   │   └── infrastructure/
│   │       ├── persistence/
│   │       │   └── postgres/    # models; mappers; repositories; UoW; migrations
│   │       ├── queries/         # реализации query handlers для chat; interaction; user
│   │       ├── integrations/
│   │       │   ├── ml/          # интеграция с ML-сервисом
│   │       │   ├── notifications/ # push-уведомления; Firebase; NoOp
│   │       │   └── transactions/ # провайдер транзакций
│   │       ├── di/
│   │       │   └── providers/   # сборка контейнера и wiring use case
│   │       ├── auth/            # JWT; password hasher
│   │       ├── s3/              # S3/MinIO engine; service
│   │       ├── config/          # settings
│   │       └── bootstrap/       # сидирование demo users
│   ├── tests/
│   │   ├── unit/
│   │   │   ├── application/     # unit-тесты use case
│   │   │   ├── domain/          # unit-тесты доменных сущностей и правил
│   │   │   └── infrastructure/  # unit-тесты интеграций; bootstrap; adapters
│   │   └── e2e/
│   │       └── api/             # e2e API-сценарии
│   ├── scripts/                 # служебные скрипты
│   ├── alembic.ini              # конфигурация миграций
│   ├── pyproject.toml           # зависимости и tooling
│   ├── Dockerfile               # образ backend-сервиса
│   └── README.md
├── docker-compose.dev.yml       # локальная разработка
├── docker-compose.test.yml      # тестовое окружение
├── docker-compose.prod.yml      # prod-окружение
├── jobs/                        # CI jobs: test; build; trigger
├── scripts/                     # скрипты верхнего уровня
└── Makefile                     # команды запуска
```

### C4 Context

```mermaid
graph TD
    user["Пользователь"]
    system["Система знакомств T<br/>mobile client + backend + ML service + PostgreSQL + MinIO"]
    push["Firebase"]
    bank["Банковая экосистема"]

    user -->|"Использует"| system
    system -->|"Отправляет уведомления"| push
    system -->|"Интегрируется"| bank
```

### C4 Container

```mermaid
graph TD
    user["Пользователь"]
    client["Web / Mobile Client"]
    postgres["PostgreSQL"]
    ml["ML Service"]
    storage["S3 / MinIO"]
    push["Firebase"]

    subgraph backend["Dating Backend"]
        api["Presentation API<br/>FastAPI<br/>routes; schemas; auth"]
        app["Application Layer<br/>use cases; commands; queries"]
        domain["Domain Layer<br/>entities; value objects; domain services"]
        db_access["Persistence Layer<br/>SQLAlchemy; repositories; UoW; migrations"]
        integrations["Integration Adapters<br/>ML; S3; Firebase; external APIs"]
    end

    user -->|"Использует"| client
    client -->|"Вызывает REST API"| api
    api -->|"Передает DTO и команды"| app
    app -->|"Применяет бизнес-правила"| domain
    app -->|"Читает и изменяет состояние"| db_access
    db_access -->|"Работает с данными"| postgres
    app -->|"Вызывает внешние сервисы"| integrations
    integrations -->|"HTTP"| ml
    integrations -->|"S3 API"| storage
    integrations -->|"Firebase Admin SDK"| push
```

## Архитектура кода

Код организован как слоистое приложение в `DDD` с `CQRS` стиле с явным разделением слоев на:

- `src/presentation` - HTTP-слой: FastAPI-приложение, роуты, схемы, зависимости безопасности, точка входа.
- `src/application` - сценарии использования: команды, и query (интерфейсы), `UseCases`, DTO и интерфейсы внешних зависимостей.
- `src/domain` - предметная область: сущности, value objects, enum'ы, доменные сервисы (межсущностная бизнес логика), исключения и интерфейсы репозиториев.
- `src/infrastructure` - технические адаптеры, реализации интерфейсов application: SQLAlchemy репозитории, реализации query, PostgreSQL, миграции, DI (библиотека Dishka), JWT, S3/MinIO, Firebase, ML-интеграция, bootstrap-логика.



### Разделение на commands и query

Сценарии использования намеренно разделены на 2 типа: commands, queries.

- `commands` - это `UseCases`, они изменяют состояния приложения и оркестрируют компоненты, используют внешние интеграции (через интерфейсы)
- `queries` - это просто сценарии использования на чтение данных, они не изменяют состояние, не используют интеграции, а просто возвращают запрошенные данные

Такой подход особенно полезен для нашего кейса, потому что в нем есть два принципиально разных класса задач:

- изменение состояния контакта и применение инвариантов: кто кому поставил лайк, есть ли мэтч, открыт ли чат, запрещен ли повторный показ, активен ли блок, можно ли отправить сообщение;
- чтение продуктовых представлений для интерфейса: лента рекомендаций, карточка профиля, история событий, список чатов, входящие лайки.

В command-сценариях нам важны транзакционность и консистентность правил, а в query-сценариях - быстрое получение read-model для клиента. Поэтому запись и чтение разделены.

### Почему выбрали такую архитектуру для кейса?

Для этого кейса ключевая сложность находится не в CRUD, а в правилах предметной области.

Backend должен быть источником истины для состояния контакта:

- был ли пользователь показан
- можно ли совершить действие
- есть ли мэтч
- открыт ли чат
- нужно ли исключить пользователя из повторной выдачи
- действуют ли ограничения из-за жалоб или блокировок.

Поэтому бизнес-правила вынесены в доменную модель и use case, а не в роуты или SQL-запросы.

Такой выбор особенно важен здесь, потому что:

- Safety и anti-abuse являются частью ядра продукта, а не дополнительной логикой, в перспективе необходимо добавить больше правил безопасности
- ML только ранжирует кандидатов, но финальное решение о выдаче принимает backend по своим правилам
- сценарии знакомства могут меняться, и их проще развивать через доменные сервисы и use case, чем через transport-слой.
- Приложение (по кейсу) работает в экосистеме банка, в нашей архитектуре подключать, заменять внешние API легко. Это не создает проблем с зависимостями, обеспечивается слабая связность.




## Отчет по бизнес-логике

### Общая модель

Сервис реализует dating-сценарий с такими основными сущностями:
- пользователь;
- рекомендации;
- взаимодействия между пользователями;
- мэтч;
- чат;
- жалоба на пользователя;
- push-уведомления.

Базовый префикс API: `/api/v1`.

Все защищенные endpoint'ы требуют `Authorization: Bearer <access_token>`.

### Пользователь

Пользователь регистрируется через `POST /users/auth/register`.

При регистрации обязательно передаются:
- `first_name`
- `second_name`
- `gender`
- `age`
- `city`
- `email`
- `in_bank_id`
- `password`

Опционально можно передать:
- `description`
- `photo_file_keys`
- `android_push_token`

Бизнес-правила пользователя:
- email нормализуется и валидируется;
- возраст должен быть в диапазоне `(14, 100)`;
- пользователь считается `ready_to_give=true`, если у него заполнены `description` и `photo_file_keys`;
- при регистрации создаются access и refresh токены;
- после регистрации пользователь может быть зарегистрирован во внешнем ML-сервисе вместе со своими транзакциями.

`android_push_token`:
- может быть передан сразу на регистрации;
- может быть изменен позже через `PATCH /users/profile`;
- может быть сброшен в `null`.

### Профиль

`GET /users/profile` возвращает профиль текущего пользователя.

`PATCH /users/profile` позволяет менять:
- `description`
- `photo_file_keys`
- `android_push_token`

Пример:

```json
{
  "description": "Люблю кофе и путешествия",
  "photo_file_keys": ["photo-1", "photo-2"],
  "android_push_token": "fcm-registration-token"
}
```

Чтобы очистить push token:

```json
{
  "android_push_token": null
}
```

### Рекомендации

`GET /recommendations` возвращает ленту кандидатов.

Источник кандидатов:
- при доступности ML используется ML-рекомендация;
- при недоступности ML используется fallback-логика из локальной базы.

Бизнес-правила выдачи:
- если текущий пользователь не найден, возвращается пустой список;
- если пользователь временно ограничен из-за жалоб, доступ к ленте запрещается;
- уже просмотренные профили повторно не выдаются;
- пользователи, с которыми уже был `LIKE`, `DISLIKE` или `BLOCK`, не выдаются;
- пользователи, которые заблокировали текущего пользователя, не выдаются;
- кандидаты, попавшие под ограничение из-за жалоб, не выдаются;
- после выдачи кандидат помечается как просмотренный;
- размер ленты ограничен настройкой `RECOMMENDATIONS_FEED_SIZE`.

Ответ:

```json
{
  "candidates": [
    {
      "user_id": "uuid",
      "first_name": "Oleg",
      "second_name": "Petrov",
      "age": 29,
      "city": "Moscow",
      "description": "Bio",
      "photo_file_keys": ["oleg-photo"],
      "explanation": ["shared cafes"]
    }
  ],
  "ml_used": true
}
```

### Взаимодействия

Поддерживаются три явных действия:
- `LIKE`
- `DISLIKE`
- `BLOCK`

Все действия можно совершать только по пользователю, который ранее был показан в ленте.

Если пользователь временно ограничен из-за жалоб, он не может выполнять действия.

#### Лайк

`POST /interactions/likes`

Request:

```json
{
  "target_user_id": "uuid"
}
```

Response:

```json
{
  "is_match": true,
  "match_id": "uuid",
  "matched_user_id": "uuid",
  "chat_id": "uuid"
}
```

Бизнес-правила лайка:
- если такой же лайк уже существует, операция идемпотентна;
- если встречного лайка еще нет, просто сохраняется `LIKE`;
- если встречный `LIKE` уже есть, создается мэтч;
- при создании нового мэтча автоматически создается чат;
- `chat_id` возвращается только если в результате текущего лайка возник новый чат;
- при создании чата отправляется push `chat_created` обеим сторонам, если у них есть `android_push_token`.

#### Дизлайк

`POST /interactions/dislikes`

Request:

```json
{
  "target_user_id": "uuid"
}
```

Response: `204 No Content`

Бизнес-правила дизлайка:
- если такой же дизлайк уже существует, операция идемпотентна;
- дизлайк не создает мэтч и не создает чат;
- дизлайк обновляет предыдущее действие, если до этого было другое взаимодействие.

#### Блокировка

`POST /interactions/blocks`

Request:

```json
{
  "target_user_id": "uuid"
}
```

Response: `204 No Content`

Бизнес-правила блокировки:
- если такой же блок уже существует, операция идемпотентна;
- блокировка обновляет предыдущее действие;
- если между пользователями уже существует чат со статусом `OPEN`, он переводится в `BLOCKED`;
- после блокировки чат остается доступным для чтения, но отправка сообщений в него запрещается;
- заблокированные связи исключаются из будущих рекомендаций.

### Мэтчи

Мэтч возникает только при взаимном `LIKE`.

Мэтч:
- создается один раз на пару пользователей;
- хранится отдельно от действий;
- не создает повторный чат, если чат уже существует;
- доступен через `GET /interactions/matches`.

`GET /interactions/matches` возвращает список мэтчей текущего пользователя.

### Жалобы

`POST /interactions/reports`

Request:

```json
{
  "target_user_id": "uuid",
  "reason": "SPAM",
  "comment": "optional"
}
```

Жалобы используются для временного ограничения пользователя.

Бизнес-правила:
- учитываются только уникальные репортеры;
- учитывается временное окно `REPORT_RESTRICTION_WINDOW_MINUTES`;
- если число уникальных жалобщиков достигает `REPORT_RESTRICTION_THRESHOLD`, пользователь временно ограничивается;
- ограниченный пользователь:
  - не может получать ленту;
  - не может лайкать, дизлайкать и блокировать.

### Чаты

Чат создается автоматически только после нового мэтча.

Отдельного endpoint'а для создания чата нет. Это означает, что пользователь может писать сообщения только тому, с кем уже произошел мэтч.

Ограничения доступа:
- чат всегда содержит ровно двух участников;
- получить чат или удалить чат может только его участник;
- отправить сообщение может только участник чата;
- если чат отсутствует, запись невозможна;
- если чат заблокирован, запись невозможна.

Статусы чата:
- `OPEN` — сообщения разрешены;
- `BLOCKED` — сообщения запрещены.

Сообщения:
- backend хранит обычный текст сообщения;
- сообщение содержит `sender_user_id`, `created_at` и `text`;
- порядок чтения сообщений — по времени создания.

#### Список чатов

`GET /chats`

Response:

```json
[
  {
    "chat_id": "uuid",
    "status": "OPEN",
    "counterpart": {
      "user_id": "uuid",
      "first_name": "Oleg",
      "second_name": "Petrov",
      "photo_file_keys": ["oleg-photo"]
    },
    "created_at": "2026-03-15T12:00:00Z",
    "updated_at": "2026-03-15T12:05:00Z"
  }
]
```

#### Получение конкретного чата

`GET /chats/{chat_id}`

Response:

```json
{
  "chat_id": "uuid",
  "status": "OPEN",
  "counterpart": {
    "user_id": "uuid",
    "first_name": "Oleg",
    "second_name": "Petrov",
    "photo_file_keys": ["oleg-photo"]
  },
  "messages": [
    {
      "message_id": "uuid",
      "sender_user_id": "uuid",
      "created_at": "2026-03-15T12:06:00Z",
      "text": "hello"
    }
  ],
  "created_at": "2026-03-15T12:00:00Z",
  "updated_at": "2026-03-15T12:06:00Z"
}
```

#### Отправка сообщения

`POST /chats/{chat_id}/messages`

Request:

```json
{
  "text": "hello"
}
```

Response:

```json
{
  "message_id": "uuid",
  "created_at": "2026-03-15T12:06:00Z"
}
```

Бизнес-правила отправки:
- сообщение можно отправить только в существующий чат;
- отправитель должен быть участником чата;
- чат должен быть в статусе `OPEN`;
- в `BLOCKED` чат запись запрещена.

#### Удаление чата

`DELETE /chats/{chat_id}`

Удаляет чат и все его сообщения для обеих сторон.

Бизнес-правила:
- удалить чат может только участник;
- удаление физическое, а не soft delete.

### Push-уведомления

Сейчас реализовано только одно push-событие:
- `chat_created` — отправляется обеим сторонам при создании нового чата после взаимного лайка.

Условия отправки:
- у получателя должен быть сохранен `android_push_token`;
- если токен не задан, уведомление не отправляется;
- если Firebase не настроен, backend работает через no-op реализацию и не падает.

Сейчас не реализовано:
- push на новое входящее сообщение;
- push на блокировку;
- push на жалобу или модерацию.

### Краткий сценарий жизненного цикла

1. Пользователь регистрируется, при желании сразу передает `android_push_token`.
2. Пользователь получает ленту рекомендаций.
3. Пользователь может поставить `LIKE`, `DISLIKE` или `BLOCK` только тем, кого уже видел в ленте.
4. Если `LIKE` становится взаимным, создаются:
   - мэтч;
   - чат;
   - push `chat_created`.
5. Пока чат в статусе `OPEN`, участники могут обмениваться сообщениями.
6. Если один из участников делает `BLOCK`, чат переходит в `BLOCKED`, запись в него становится невозможной.
7. Любой участник может удалить чат целиком.
