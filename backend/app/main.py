from fastapi import FastAPI

from apps.auth.routers import router_auth
from apps.products.routers import router_categories, router_products
from settings import settings
from apps.users.routers import router_users
import sentry_sdk

sentry_sdk.init(
    dsn=settings.SENTRY_DNS,
)


def get_application() -> FastAPI:
    _app = FastAPI(
        title='backend new',
        root_path='/api',
        debug=settings.DEBUG
    )

    _app.include_router(router_users, prefix='/users', tags=['Users'])
    _app.include_router(router_auth, prefix='/auth', tags=['Authentification'])
    _app.include_router(router_categories, prefix='/categories', tags=['Category', "Products"])
    _app.include_router(router_products, prefix='/products', tags=["Products"])

    return _app


app = get_application()
