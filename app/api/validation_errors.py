from fastapi.exception_handlers import request_validation_exception_handler
from fastapi.responses import JSONResponse


async def safe_validation_handler(request, exc):
    if request.url.path.startswith("/auth/"):
        errors = [{"loc": e["loc"], "msg": e["msg"], "type": e["type"]} for e in exc.errors()]
        return JSONResponse(status_code=422, content={"detail": errors})
    return await request_validation_exception_handler(request, exc)
