import logging
from collections.abc import AsyncIterator, Generator
from contextlib import asynccontextmanager
from typing import Annotated

from fastapi import Depends, FastAPI, HTTPException, Query, Request, Response, status
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session

from app.config import Settings, get_settings
from app.database import Base, check_db_health, create_db_engine, create_session_factory
from app.logging_config import setup_logging
from app.metrics import metrics_response, prometheus_middleware
from app.schemas import (
    HealthResponse,
    OrderCreate,
    OrderResponse,
    ProductCreate,
    ProductResponse,
    ProductUpdate,
)
from app.services import (
    create_order,
    create_product,
    delete_product,
    get_order,
    get_product,
    list_orders,
    list_products,
    update_product,
)

logger = logging.getLogger("nutech.api")


def get_db(request: Request) -> Generator[Session, None, None]:
    """Yield a database session bound to the current FastAPI app instance."""
    session_factory = request.app.state.session_factory
    db = session_factory()
    try:
        yield db
    finally:
        db.close()


DbSession = Annotated[Session, Depends(get_db)]


def create_app(settings: Settings | None = None, *, use_static_pool: bool = False) -> FastAPI:
    """Create and configure a FastAPI application instance."""
    app_settings = settings or get_settings()
    setup_logging(app_settings.log_level)
    engine = create_db_engine(app_settings.database_url, use_static_pool=use_static_pool)
    session_factory = create_session_factory(engine)

    @asynccontextmanager
    async def lifespan(application: FastAPI) -> AsyncIterator[None]:
        Base.metadata.create_all(bind=application.state.engine)
        logger.info(
            "Starting %s (env=%s, version=%s)",
            app_settings.app_name,
            app_settings.app_env,
            app_settings.app_version,
        )
        yield
        application.state.engine.dispose()
        logger.info("Shutting down %s", app_settings.app_name)

    application = FastAPI(
        title=app_settings.app_name,
        version=app_settings.app_version,
        lifespan=lifespan,
    )
    application.state.settings = app_settings
    application.state.engine = engine
    application.state.session_factory = session_factory
    application.middleware("http")(prometheus_middleware)

    @application.get("/")
    def root() -> dict[str, str]:
        return {
            "service": app_settings.app_name,
            "version": app_settings.app_version,
            "environment": app_settings.app_env,
            "status": "running",
        }

    @application.get("/health", response_model=HealthResponse)
    def health_check(db: DbSession, response: Response) -> HealthResponse:
        if check_db_health(db):
            return HealthResponse(
                status="healthy",
                database="connected",
                environment=app_settings.app_env,
                version=app_settings.app_version,
            )
        response.status_code = status.HTTP_503_SERVICE_UNAVAILABLE
        return HealthResponse(
            status="unhealthy",
            database="disconnected",
            environment=app_settings.app_env,
            version=app_settings.app_version,
        )

    @application.get("/metrics")
    def metrics() -> Response:
        return metrics_response()

    @application.get("/api/v1/products", response_model=list[ProductResponse])
    def get_products(
        db: DbSession,
        category: Annotated[str | None, Query()] = None,
        search: Annotated[str | None, Query()] = None,
    ) -> list[ProductResponse]:
        return list_products(db, category=category, search=search)

    @application.post(
        "/api/v1/products",
        response_model=ProductResponse,
        status_code=status.HTTP_201_CREATED,
    )
    def add_product(payload: ProductCreate, db: DbSession) -> ProductResponse:
        return create_product(db, payload)

    @application.get("/api/v1/products/{product_id}", response_model=ProductResponse)
    def read_product(product_id: int, db: DbSession) -> ProductResponse:
        try:
            return get_product(db, product_id)
        except LookupError as exc:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)
            ) from exc

    @application.put("/api/v1/products/{product_id}", response_model=ProductResponse)
    def edit_product(
        product_id: int,
        payload: ProductUpdate,
        db: DbSession,
    ) -> ProductResponse:
        try:
            return update_product(db, product_id, payload)
        except LookupError as exc:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)
            ) from exc
        except ValueError as exc:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)
            ) from exc

    @application.delete(
        "/api/v1/products/{product_id}",
        status_code=status.HTTP_204_NO_CONTENT,
    )
    def remove_product(product_id: int, db: DbSession) -> None:
        try:
            delete_product(db, product_id)
        except LookupError as exc:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)
            ) from exc
        except ValueError as exc:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)
            ) from exc

    @application.get("/api/v1/orders", response_model=list[OrderResponse])
    def get_orders(db: DbSession) -> list[OrderResponse]:
        return list_orders(db)

    @application.post(
        "/api/v1/orders",
        response_model=OrderResponse,
        status_code=status.HTTP_201_CREATED,
    )
    def add_order(payload: OrderCreate, db: DbSession) -> OrderResponse:
        try:
            return create_order(db, payload)
        except LookupError as exc:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)
            ) from exc
        except ValueError as exc:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)
            ) from exc

    @application.get("/api/v1/orders/{order_id}", response_model=OrderResponse)
    def read_order(order_id: int, db: DbSession) -> OrderResponse:
        try:
            return get_order(db, order_id)
        except LookupError as exc:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)
            ) from exc

    @application.get("/api/v1/simulate-error")
    def simulate_error() -> JSONResponse:
        logger.error("Simulated HTTP 500 error triggered for alerting verification")
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={"detail": "Simulated internal server error"},
        )

    return application


app = create_app()
