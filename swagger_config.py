from fastapi.openapi.utils import get_openapi

API_TITLE = "API de Gestão de Pedidos de Pizzaria"
API_VERSION = "1.0.0"
API_DESCRIPTION = "API para gerenciar pedidos de uma pizzaria"

def custom_openapi(app):
    if app.openapi_schema:
        return app.openapi_schema
    app.openapi_schema = get_openapi(
        title=API_TITLE,
        version=API_VERSION,
        description=API_DESCRIPTION,
        routes=app.routes,
    )
    return app.openapi_schema