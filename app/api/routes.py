from fastapi import APIRouter

router = APIRouter()


@router.get("/")
def root():
    return {"service": "CloudTasks", "version": "0.4.1"}


@router.get("/health")
def health():
    return {"status": "ok"}


@router.get("/about")
def about():
    return {
        "service": "CloudTasks",
        "purpose": "Учебный сервис управления задачами",
        "stage": "Контейнерная лаборатория (0.4.1)",
    }


@router.get("/info")
def info():
    return {
        "project": "CloudTasks",
        "author": "masamunek26-gif",
        "lesson": 4,
        "description": "Стартовый облачный сервис для управления учебными задачами",
    }
