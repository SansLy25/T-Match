from dishka.integrations.fastapi import setup_dishka
from fastapi import FastAPI
from fastapi.exceptions import RequestValidationError

from src.infrastructure.di.container import create_container
from src.presentation.api.error_handlers import base_error_handler, validation_error_handler
from src.presentation.api.exceptions import BaseError
from src.presentation.api.routes.v1 import v1_router


def create_app() -> FastAPI:
    application = FastAPI(root_path="/api", debug=True)
    
    application.add_exception_handler(BaseError, base_error_handler)  # type: ignore
    application.add_exception_handler(RequestValidationError, validation_error_handler)  # type: ignore
    
    application.include_router(v1_router)
    
    return application


app = create_app()
container = create_container()
setup_dishka(container, app)
