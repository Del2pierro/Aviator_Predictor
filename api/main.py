import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv
from api import status, history, predict

# Charger le fichier .env
load_dotenv()

app = FastAPI(
    title="Aviator Prediction API",
    description="API de calcul et de prédiction modulaire pour le système de tracking Aviator",
    version="2.0.0"
)

# Configuration de CORS dynamique (on pourrait aussi le mettre dans le .env !)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(status.router)
app.include_router(history.router)
app.include_router(predict.router)
