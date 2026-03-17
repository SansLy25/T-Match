- [Запуск](#запуск)
  - [Локальная разработка](#локальная-разработка)
  - [Запуск в PRODе](#запуск-в-prodе)
- [Тестовые данные](#тестовые-данные)
- [Архитектура кода и файловая структура](#архитектура-кода-и-файловая-структура)
  - [Структура репозитория](#структура-репозитория)
  - [Архитектура кода](#архитектура-кода)
- [Архитектура сервиса](#архитектура-сервиса)
  - [C4 Context](#c4-context)
  - [C4 Container](#c4-container)
  - [Описание взаимодействия сервисов](#описание-взаимодействия-сервисов)
  - [Стек и почему он выбран](#стек-и-почему-он-выбран)
- [Тестирование и CI/CD](#тестирование-и-cicd)
  - [Покрытие](#покрытие)
  - [CI/CD](#cicd)
  - [Добавление изменений](#добавление-изменений)
- [Схема данных и миграции](#схема-данных-и-миграции)
  - [Миграции](#миграции)
  - [Схема данных БД](#схема-данных-бд)
- [Состояния и основной сценарий](#состояния-и-основной-сценарий)
  - [Диаграмма состояний пользователя](#диаграмма-состояний-пользователя)
  - [Объяснение состояний](#объяснение-состояний)
  - [Основной сценарий](#основной-сценарий)
- [Эксплуатация](#эксплуатация)
  - [Логирование](#логирование)
  - [Observability, мониторинг](#observability-мониторинг)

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


### Рекомендации и ограничения

- `RECOMMENDATIONS_FEED_SIZE` - сколько кандидатов максимум возвращается в одной ленте.
- `RECOMMENDATIONS_ML_TOP_K` - сколько кандидатов запрашивается у ML до пост-фильтрации.
- `REPORT_RESTRICTION_THRESHOLD` - число уникальных жалобщиков, после которого пользователь временно ограничивается.
- `REPORT_RESTRICTION_WINDOW_MINUTES` - временное окно для ограничения по жалобам.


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
Для запуска в проде и деплоя используется CI/CD (см раздел Тестирование для описания пайплайна). У нас мультиреп, поэтому CI/CD разделен по репозиториям, часть пайплайна выполняется в этом репозитории (до build включительно), часть с деплоем в `infra`. Для деплой части CI/CD см. доку в репозитории `infra` (общий devOps репозиторий)

# Тестовые данные
Можно использовать 1000 пользователей, для входа используйте эндоинт `/login`, нужно указать такие креды:

```json
{
  "email": "seed.user.0007@example.com",
  "password": "Password123!"
}
```
Где после user. можно менять цифры на любые другие от 0001 до 1000 (должно быть 4 цифры).

После скопировать access токен и вставить в swagger


# Архитектура кода и файловая структура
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

# Архитектура сервиса

### C4 Context

```mermaid
graph TD
    user["Пользователь"]
    system["T-Match"]

    subgraph ext["Внешние системы"]
        push["Firebase Cloud Message"]
        bank_tx["Банк: транзакции (мок)"]
        bank_auth["Банк: авторизация (мок)"]
    end

    user --> system
    system --> push
    system --> bank_tx
    system --> bank_auth

    classDef person fill:#f4efe6,stroke:#7a5c2e,color:#2b2115;
    classDef system fill:#e6f4ea,stroke:#2f6b3d,color:#16311d;
    classDef external fill:#e8f0fe,stroke:#3457b1,color:#172b57;

    class user person;
    class system system;
    class push,bank_tx,bank_auth external;
```

### C4 Container

```mermaid
graph TB
    user["Пользователь"]

    subgraph tmatch["T-Match"]
        direction TB
        mobile["Mobile"]

        subgraph runtime[" "]
            direction LR

            subgraph backend["Backend"]
                direction LR
                be_nginx["nginx"]
                api["API"]
                postgres[("Postgres")]
                minio[("MinIO (s3)")]
                obs["Grafana/Loki/Prometheus"]
            end

            subgraph ml["ML"]
                direction LR
                ml_nginx["nginx"]
                ml_service["ML service"]
                ml_s3[("MinIO (s3)")]
                mlflow["MLflow"]
            end
        end
    end

    push["Firebase"]
    bank_tx["Банк: транзакции (мок)"]
    bank_auth["Банк: авторизация (мок)"]

    user --> mobile
    mobile --> be_nginx
    be_nginx --> api

    api --> postgres
    api --> minio
    api --> obs
    ml_nginx --> ml_service
    ml_service --> ml_s3
    ml_service --> mlflow
    api --> ml_nginx

    api --> push
    api --> bank_tx
    api --> bank_auth

    classDef person fill:#f4efe6,stroke:#7a5c2e,color:#2b2115;
    classDef app fill:#e6f4ea,stroke:#2f6b3d,color:#16311d;
    classDef infra fill:#fff4d6,stroke:#9a6b16,color:#4d3408;
    classDef storage fill:#e8f0fe,stroke:#3457b1,color:#172b57;
    classDef external fill:#fce8e6,stroke:#b13c2e,color:#5c1c14;

    class user person;
    class mobile,api,ml_service app;
    class be_nginx,ml_nginx,obs,mlflow infra;
    class postgres,minio,ml_s3 storage;
    class push,bank_tx,bank_auth external;
```

> [!IMPORTANT]
> **Банк: транзакции (мок) и Банк: авторизация (мок) - это внешние системы банка, в которые интегрируются приложение (так нужно по кейсу). Первый нужен для получение транзакций пользователя для передачи их в ML, а второй для регистрации пользователя в системе и переносе данных (имя, город и тд). Сейчас это замокано, поскольку нет доступа к реальным системам.**  

### Описание взаимодействия сервисов

- `Mobile -> Backend API` - мобильный клиент работает только через backend и не хранит продуктовую истину о состоянии контактов.
- `Backend API -> Postgres` - все ключевые продуктовые состояния сохраняются в основной БД: пользователь, действия, мэтчи, чаты, жалобы, аудит.
- `Backend API -> MinIO` - backend управляет фото и файлами пользователей через объектное хранилище.
- `Backend API -> ML` - backend регистрирует пользователя в ML, передает транзакционные сигналы, запрашивает ранжирование кандидатов и отправляет события взаимодействий.
- `ML -> MinIO (s3) / MLflow` - ML-контур хранит артефакты, данные и историю экспериментов отдельно от продуктового backend-контура.
- `Backend API -> Firebase` - push-уведомления отправляются как побочный эффект после успешного изменения состояния.
- `Backend API -> Банк: транзакции` - получает данные, которые используются как один из сигналов для рекомендаций.
- `Backend API -> Банк: авторизация` - использует внешний контур авторизации и банковые атрибуты пользователя.

#### Как backend взаимодействует с ML

- При регистрации пользователя backend собирает профиль, фото и транзакции и отправляет их в ML для первичной регистрации пользователя.
- Для сидовых пользователей backend может делать batch-регистрацию в ML отдельными пачками.
- При построении ленты backend запрашивает у ML ранжированный список кандидатов по `in_bank_id` пользователя и получает:
  - список кандидатов;
  - `explanation_preview`;
  - `candidate_user_tags`.
- После ответа ML backend не отдает результат клиенту напрямую, а применяет собственные продуктовые фильтры:
  - исключает уже просмотренные профили;
  - исключает пользователей после `DISLIKE` и `BLOCK`;
  - исключает пользователей, которые заблокировали текущего;
  - исключает пользователей под ограничением из-за жалоб.
- Если ML недоступен или возвращает ошибку, backend переключается на fallback-логику рекомендаций из локальной базы. Это важно для кейса, потому что выдача должна оставаться рабочей даже при деградации ML.
- После ключевых действий backend отправляет в ML события взаимодействий:
  - `LIKE`
  - `DISLIKE`
  - `BLOCK`
  - `UNBLOCK`
  - `REPORT`
  - `MESSAGE`

Ключевая граница ответственности здесь такая:

- `ML` отвечает за ранжирование и объяснения совместимости;
- `backend` отвечает за допустимость показа, консистентность contact state и safety-ограничения.

### Стек и почему он выбран

- `FastAPI` - Выбран как легкий backend-контур для большого количества прикладных сценариев: профиль, рекомендации, interactions, chats, files, audit.
- `Postgres` - Используется как основное хранилище, так как наши данные во многом структурны, в NoSQL потребности нет
- `MinIO (S3)` - На бэке выбрали, поскольку храним множество фотографий пользователей, для этого идеально подходит S3
- `ML service` - Вынесен в отдельный сервис, потому что ранжирование кандидатов и explainability должны развиваться независимо от backend-логики. При этом backend сохраняет право финального решения о допустимости показа.
- `Firebase` - Фактически безальтернативный сервис для отправки уведомлений на Android
- `MLflow` и отдельное `S3` на стороне ML - Нужны для жизненного цикла моделей: хранение артефактов, воспроизводимость экспериментов и независимый релиз ML-части.
- `nginx` - Высокопроизводительный веб сервер, в сервисе где каждый пользователь постоянно отправляет события большая нагрузка, nginx хорошо с этим справляется +обратный прокси
- `Grafana/Loki/Prometheus` для того, чтобы следить за логами, наблюдать деградацию рекомендаций, сбои и продуктовые метрики.


# Тестирование и CI/CD
## Покрытие
**Покрытие: 85+%** Тесты покрывают основную логику, критические пути, вызовы внешних сервисов (через моки) и другие моменты. Есть как e2e тесты, так и unit, негативные сценарии также проверяются, директория тестов `backend/tests`

Тесты прогоняются в CI/CD. **Есть отчет по покрытию в `CI/CD` (джоба tests)**

## CI/CD
### Описание джоб:

- `secret_detection` - проверяет наличие сикретов в репозитории
- `uv_install` - устанавливает завимости для тестов
- `tests` - запускает тесты, стоит отчет и покрытие
- `build_images` - билдит образы и пушит их в реджистри
- `treigger-infra` - триггерит джобу в репозитории `infra` пайплайн продолжается там, выполняются джобы по деплою через ansible (см репозиторий `infra`)

Процесс деплоя, ansible, можно посмотреть в репозитории `infra`

## Добавление изменений
Наличие тестирования в CI/CD, большое покрытие, миграции обеспечивают безопасное добавление изменений

# Схема данных и миграции
## Миграции

Для миграций используется alembic, сами версии лежат в `/infrastructure/persistence/postgres/migrations/versions`

Для создания и применения миграций используется:
```bash
uv run alembic revision --autogenerate -m "описание"
uv run alembic upgrade head
```

Откат:
```bash
uv run alembic downgrade <revision_id>
```

## Схема данных БД

![ER diagram](./images/ER.png)

Кратко по таблицам:

- `users` - основной профиль пользователя: идентичность, анкетные поля, фото, push token.
- `refresh_tokens` - выданные refresh token для сессий пользователя.
- `transactions` - мок данных по транзакциям пользователя, которые используются для ML и рекомендаций. (в реальной системе используется API Т-банка)
- `viewed_profiles` - факт показа профиля в выдаче.
- `user_actions` - явные действия пользователя над другим пользователем: `LIKE`, `DISLIKE`, `BLOCK`.
- `user_reports` - жалобы на пользователей; используются для anti-abuse и временных ограничений.
- `matches` - зафиксированные взаимные лайки; именно отсюда начинается сценарий общения.
- `chats` - канал общения между двумя пользователями после мэтча; хранит статус чата.
- `chat_messages` - сообщения внутри чата.
- `audit_events` - история ключевых событий для пользователя: лайки, мэтчи, блокировки, жалобы.

# Состояния и happy path

## Диаграмма состояний пользователя

```mermaid
stateDiagram-v2
    [*] --> NotSeen

    NotSeen --> Viewed: profile_shown
    Viewed --> Liked: like
    Viewed --> Disliked: dislike
    Viewed --> Blocked: block
    Viewed --> Reported: report


    Liked --> Matched: reciprocal_like
    Liked --> Reported: report

    Matched --> ChatOpen: chat_created
    ChatOpen --> ChatBlocked: block
    ChatOpen --> Reported: report

    Blocked --> Viewed: unblock
    ChatBlocked --> ChatOpen: unblock
    Disliked --> Hidden: excluded_from_feed
    Blocked --> Hidden: excluded_from_feed
    Reported --> Banned: reports_threshold_reached
    Reported --> Hidden: restriction_or_manual_exit
    Banned --> Hidden: excluded_from_feed
    ChatBlocked --> Hidden: blocked_contact

    Hidden --> [*]
```

Показывает продуктовые состояния пользователя по отношению к другому пользователю


## Объяснение состояний

Краткие пояснения:

- `Viewed` - профиль уже был показан пользователю, поэтому по нему разрешены действия `like`, `dislike`, `block`, `report`. Показ засчитывается, если получены рекомендации или входящие лайки
- `IncomingLike` - альтернативная точка входа в сценарий: пользователь видит не общую рекомендацию, а входящий лайк, но может совершать те же действия.
- `Hidden` - техническое конечное состояние, в котором контакт больше не должен попадать в выдачу или текущий пользовательский поток.
- `Banned` - состояние временного ограничения пользователя из-за превышения порога жалоб; в нем пользователь теряет доступ к части интеракций.
- `unblock` - переход не создает новое знакомство заново, а возвращает контакт в доступное состояние, если блокировка снята.
- `reports_threshold_reached` - это не одно действие `report`, а накопленный результат нескольких жалоб в заданном окне времени.

## Основной сценарий

```mermaid
sequenceDiagram
    participant U as User
    participant M as Mobile
    participant API as Backend API
    participant DB as PostgreSQL
    participant ML as ML Service
    participant PUSH as Firebase

    U->>M: Открывает приложение
    M->>API: Авторизация
    API->>DB: Создает user и refresh token
    API->>ML: Регистрирует пользователя и транзакции
    API-->>M: Access token + профиль

    U->>M: Открывает ленту
    M->>API: GET /recommendations
    API->>DB: Загружает user, viewed_profiles, actions, reports
    API->>ML: Запрашивает рекомендации
    ML-->>API: Кандидаты + explanation + tags
    API->>DB: Фильтрует кандидатов и сохраняет viewed_profiles
    API-->>M: Персонализированная выдача

    U->>M: Ставит лайк
    M->>API: POST /interactions/likes
    API->>DB: Проверяет, что профиль был показан
    API->>DB: Сохраняет LIKE

    alt Есть взаимный лайк
        API->>DB: Создает match и chat
        API->>DB: Пишет audit events
        API->>ML: Отправляет event LIKE
        API->>PUSH: Отправляет match notification
        API-->>M: match_id + chat_id

        U->>M: Открывает чат
        M->>API: POST /chats/{chat_id}/messages
        API->>DB: Проверяет доступ и статус чата
        API->>DB: Сохраняет сообщение
        API->>ML: Отправляет event MESSAGE
        API->>PUSH: Отправляет message notification
        API-->>M: message_id + created_at
    else Взаимного лайка пока нет
        API->>DB: Пишет audit event для получателя
        API->>ML: Отправляет event LIKE
        API->>PUSH: Отправляет like notification
        API-->>M: Успешный ответ без match
    end
```

Эта диаграмма показывает основной backend-flow: где состояние меняется в БД, где backend обращается к ML, и в какой момент создаются побочные эффекты вроде push-уведомлений.


## Основной путь через эндпоинты

Основной happy path на уровне API выглядит так:

1. `POST /api/v1/users/auth/register` или `POST /api/v1/users/auth/login`  
   Пользователь входит в систему и получает `access_token` / `refresh_token`.
2. `GET /api/v1/users/profile`  
   Клиент получает текущий профиль и проверяет, достаточно ли он заполнен для участия в сценарии знакомств.
3. `GET /api/v1/recommendations`  
   Backend запрашивает ML-рекомендации, фильтрует их по своим правилам и возвращает выдачу.
4. `POST /api/v1/interactions/likes`  
   Пользователь лайкает показанного кандидата.
5. Если лайк взаимный, backend создает `match` и `chat`, после чего клиент получает `chat_id`.
6. `GET /api/v1/chats` или `GET /api/v1/chats/{chat_id}`  
   Клиент получает список чатов или открывает конкретный чат после мэтча.
7. `POST /api/v1/chats/{chat_id}/messages`  
   Пользователь отправляет первое сообщение, и сценарий переходит в стадию общения.

Дополнительный вход в тот же сценарий возможен через:

- `GET /api/v1/interactions/incoming_likes` - если пользователь начинает не из общей выдачи, а из списка входящих лайков.


# Эксплуатация

## Логирование
Логируются входщие запросы на бэкенд, запросы во внешние сервисы, ML, S3 и др события. Конфиденциальная информация не логируется.

## Observability, мониторинг
**ВХОД В GRAFANA ОСУЩЕСТВЛЯЕТСЯ ЧЕРЕЗ КРЕДЫ `admin:admin`**. Это нужно для быстроты демонстрации, в реальном сервисе желательно поменять пароль на более сложный.
Grafana доступна по пути `https://team-25-backend-machine-bdf8bd.pages.prodcontest.ru/grafana`

Для мониторинга сервиса бекенда используется Grafana. Для неё настроены:
- Prometheus 
- Loki 

**Prometheus** экспортирует метрики приложения, которые связаны с мониторингом приложения \
(например, среднее время ответа, использование CPU и памяти). Для проверки перейдите в dashboards и выберите FastAPI dashboard.

![Метрики](./images/grafana_metrics.png)

Это помогает быстро узнать, есть ли проблемы в сервисе, без использования отладчика и ручных действий. 

**Loki** агрегирует логи сервисов, позволяя удобно контролировать каждый сервис, не подключаясь к виртуальной машине вручную. Логи сохраняются в течение 7 дней, после чего очищаются.
**ВАЖНО**: чтобы логи появились, нажмите на filter by labels и выберите в всплывающем меню container. При надобности можете отфильтровать по имени контейнера.

![Логи](./images/grafana_logs.png)

**PostgreSQL** - база данных, используемая сервисом бекенда. В дашбордах используется для подсчёта бизнес-метрик (через SELECT-запросы), например количества регистраций пользователя. Для проверки перейдите в dashboards и выберите Бизнес-метрики.

![Бизнес-метрики](./images/grafana_business.png)
