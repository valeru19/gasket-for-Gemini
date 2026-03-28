from contextlib import contextmanager, asynccontextmanager
from ipaddress import ip_address

from fastapi import FastAPI, Body, Request
from fastapi.middleware.cors import CORSMiddleware

from db import engine, Base, get_user_requests, add_request_data
from gemini_client import get_answer_from_gemini


@asynccontextmanager
async def lifespan(app: FastAPI):
     Base.metadata.create_all(engine)
     print("Все таблицы созданы")
     yield

app = FastAPI(
    lifespan=lifespan,
    title="Мой стартап",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5500",
        "http://127.0.0.1:5500",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/requests")
def get_my_requests(request: Request):
    user_ip_address = request.client.host
    print(f"{user_ip_address=}")
    user_requests = get_user_requests(ip_address=user_ip_address)
    return [
        {
            "id": request_item.id,
            "ip_address": request_item.ip_address,
            "prompt": request_item.prompt,
            "response": request_item.response,
        }
        for request_item in user_requests
    ]

@app.post("/requests")
def send_prompt(
        request: Request,
        prompt: str = Body(embed=True),
):
    user_ip_address = request.client.host
    answer = get_answer_from_gemini(prompt)
    add_request_data(
        ip_address=user_ip_address,
        prompt=prompt,
        response=answer,
    )
    return {"answer":answer}
