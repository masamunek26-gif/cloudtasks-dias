from fastapi import APIRouter
from pydantic import BaseModel

router = APIRouter(prefix="/lab", tags=["HTTP laboratory"])


class MessageIn(BaseModel):
    text: str


@router.get("/message")
def read_message(text: str = "hello"):
    return {"method": "GET", "text": text}


@router.get("/messages/{message_id}")
def read_message_id(message_id: int):
    return {"method": "GET", "message_id": message_id}


@router.post("/message")
def receive_message(message: MessageIn):
    return {"method": "POST", "text": message.text, "saved": False}


@router.put("/message")
def replace_message(message: MessageIn):
    return {"method": "PUT", "text": message.text, "saved": False}


@router.delete("/message")
def delete_message():
    return {"method": "DELETE", "deleted": False}