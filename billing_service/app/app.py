from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from loguru import logger

from .api import billing_router, health_check_router
from .config import Config, config

SUMMARY = """API Billing сервиса"""


def init_app(config: Config) -> FastAPI:
    """Метод инициализации приложения FastAPI.

    Args:
        config (Config): Конфигурация приложения.

    Returns:
        FastAPI: Приложение FastAPI.
    """
    logger.configure(extra={"tag": config.config_name})
    logger.add(**config.logger_conf.as_dict)

    @asynccontextmanager
    async def app_lifespan(app: FastAPI) -> AsyncGenerator[None]:
        """Метод управления жизненным циклом приложения.

        Args:
            app (FastAPI): Приложение FastAPI.

        Returns:
            AsyncGenerator[None]: Переча управления интерпретатору.
        """
        yield

    app = FastAPI(
        title="API Billing Service",
        summary=SUMMARY,
        version="0.1.1",
        lifespan=app_lifespan,
    )

    app.include_router(health_check_router)
    app.include_router(billing_router)

    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    return app


app = init_app(config)
