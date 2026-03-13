# Dating Service Architecture Report

## Overview
The Dating Service backend is built using **Python 3.12+** and follows **Clean Architecture** (also known as Domain-Driven Design or Hexagonal Architecture). The application is structured into four distinct layers: Domain, Application, Infrastructure, and Presentation. This separation of concerns ensures that the core business logic is independent of external frameworks, databases, and UI components.

## Technology Stack
- **Web Framework:** FastAPI (with Uvicorn as the ASGI server)
- **Database:** PostgreSQL accessed asynchronously via `asyncpg`
- **ORM:** SQLAlchemy 2.0+ 
- **Migrations:** Alembic
- **Dependency Injection:** Dishka
- **Configuration:** Pydantic Settings
- **Authentication & Security:** 
  - Password Hashing: `argon2-cffi`
  - JWT Tokens: `python-jose[cryptography]`
- **Storage:** Amazon S3 compatibility via `aioboto3` / `aiobotocore`
- **Typing & Validation:** Pydantic (extensively used in schemas and settings)

## Architectural Layers

### 1. Domain Layer (`src/domain`)
The core of the application containing the business logic, entities, value objects, and domain exceptions. It has no dependencies on any other layer.
- **Entities:** E.g., `User` entity, representing the core user model with fields like `id`, `first_name`, `second_name`, `gender`, `in_bank_id`, `email`, `description`, `photo_file_keys`, and `hashed_password`.
- **Value Objects & Enums:** Encapsulate primitive types and specific choices (e.g., `Gender`).
- **Interfaces:** Definitions for repositories and other external services that the domain relies on.

### 2. Application Layer (`src/application`)
Contains application-specific business rules and use cases. It orchestrates the flow of data to and from the domain entities, and directs those entities to use domain business rules to achieve the goals of the usecase.

### 3. Infrastructure Layer (`src/infrastructure`)
Implements the interfaces defined in the domain layer and handles communication with external systems.
- **Persistence (`postgres`):** Contains SQLAlchemy models, Repository implementations, Data Mappers (converting between SQLAlchemy models and Domain entities), Alembic migrations, and Unit of Work (`uow.py`) definitions.
- **Dependency Injection (`di`):** Dishka setup for providing dependencies across the application.
- **Storage (`s3`):** Implementation details for interacting with AWS S3 / MinIO for photo storage.
- **Authentication (`auth`):** Implementation of password hashing, token generation, and crypto utilities.

### 4. Presentation Layer (`src/presentation`)
The entry point of the application, responsible for handling user requests and returning responses.
- **API (`api`):** The FastAPI application containing routers, endpoints (`v1`), dependency providers for FastAPI, and Pydantic request/response schemas.
  - Endpoints are grouped by feature, e.g., `users/auth.py`, `users/profile.py`, `users/token.py`.
- **Error Handlers:** Global exception handling to translate domain exceptions into standard HTTP responses.

## Request Flow
1. **HTTP Request** arrives at FastAPI `Presentation` layer.
2. Request data is validated using Pydantic schemas.
3. The endpoint uses Dishka to inject the required **Use Case (Application layer)**.
4. The Use Case orchestrates the logic, calling **Repositories (Infrastructure layer)** to fetch/save **Entities (Domain layer)**.
5. The Entity executes core business logic.
6. The Use Case returns results to the endpoint, which formats the HTTP response.

## Extensibility
The Clean Architecture approach makes it highly extensible. Adding a new feature involves:
1. Defining the Domain Entities and rules.
2. Writing the Application Use Cases.
3. Implementing persistent storage in Infrastructure (SQLAlchemy model + Repository).
4. Updating Dishka providers.
5. Adding FastAPI endpoints in Presentation.
