from fastapi import APIRouter

router = APIRouter()


@router.get("/")
def root():
    return {"service": "CloudTasks", "version": "0.2.0"}


@router.get("/health")
def health():
    return {"status": "ok"}


@router.get("/about")
def about():
    return {
        "service": "CloudTasks",
        "purpose": "Учебный сервис управления задачами",
        "stage": "Первое серверное приложение",
    }


@router.get("/info")
def info():
    return {
        "project": "CloudTasks",
        "author": "masamunek26-gif",
        "lesson": 4,
        "description": "Стартовый облачный сервис для управления учебными задачами",
    }
