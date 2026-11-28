"""FastAPI application entrypoint for Bat Algorithm x Diet Problem."""

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from api.routes import router

app = FastAPI(
    title="Bat Algorithm × Diet Problem API",
    version="1.0.0",
    description="API لایهٔ دمو برای حل مسئلهٔ رژیم غذایی با الگوریتم خفاش و مقایسه با LP",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:4173",
        "http://127.0.0.1:4173",
        "http://localhost:3000",
        "http://127.0.0.1:3000",
        "*",
    ],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(
    _request: Request,
    exc: RequestValidationError,
) -> JSONResponse:
    """Return concise Persian-friendly validation messages as {detail: ...}."""
    messages: list[str] = []
    for err in exc.errors():
        msg = str(err.get("msg", "ورودی نامعتبر است."))
        if msg.startswith("Value error, "):
            msg = msg[len("Value error, "):]
        messages.append(msg)
    detail = " | ".join(dict.fromkeys(messages)) or "پارامترهای ورودی نامعتبر هستند."
    return JSONResponse(status_code=422, content={"detail": detail})


app.include_router(router, prefix="/api")
