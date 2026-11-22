from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from api.v1.books import router as book_router
from core.exceptions import BookNotFound

app = FastAPI()

# Настройка CORS для работы с фронтендом
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost",
        "http://localhost:80",
        "http://localhost:5173",
        "http://127.0.0.1",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.exception_handler(BookNotFound)
async def book_not_found_exception_handler(rq: Request, exc: BookNotFound):
    return JSONResponse(status_code=404, content={"error": exc.message})


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(rq: Request, exc: RequestValidationError):
    # Сохраняем ожидаемый формат для POST /api/books
    if rq.method == "POST" and rq.url.path == "/api/books":
        return JSONResponse(
            status_code=400,
            content={"error": "Cannot create book with invalid payload"},
        )

    # Возвращаем 400 для GET /api/books/{id} и остальных ошибок валидации
    return JSONResponse(
        status_code=400,
        content={"error": "Invalid request parameters"},
    )


app.include_router(router=book_router)
