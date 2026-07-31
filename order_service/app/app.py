from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from loguru import logger

from .api import health_check_router, order_router
from .config import Config, config

SUMMARY = """API для взаимодействия с Order Service"""


def init_app(config: Config) -> FastAPI:
    """Метод инициализации приложения FastAPI.

    Args:
        config (Config): Конфигурация приложения.

    Returns:
        FastAPI: Приложение AcquiringAPI.
    """
    logger.configure(extra={"tag": config.config_name})
    logger.add(**config.logger_conf.as_dict)

    @asynccontextmanager
    async def app_lifespan(app: FastAPI) -> AsyncGenerator[None]:
        """Метод управления жизненным циклом приложения.

        Args:
            app (AcquiringAPI): Приложение Hello-world.

        Returns:
            AsyncGenerator[None]: Переча управления интерпретатору.
        """
        yield

    app = FastAPI(
        title="API Order Service",
        summary=SUMMARY,
        version="0.1.1",
        lifespan=app_lifespan,
    )

    app.include_router(health_check_router)
    app.include_router(order_router, prefix="/api/v1")

    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    return app


app = init_app(config)
