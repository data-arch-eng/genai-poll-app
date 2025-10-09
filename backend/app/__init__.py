# backend/app/__init__.py

from fastapi import FastAPI

app = FastAPI()

from .api import polls, chat, analysis

app.include_router(polls.router)
app.include_router(chat.router)
app.include_router(analysis.router)