from fastapi import FastAPI
from api.router import route_query
from api.schemas import QueryRequest, QueryResponse
from datetime import datetime
import os

app = FastAPI()

LOG_FILE = "logs/app.log"

def log_event(text: str):
    with open(LOG_FILE, "a") as f:
        f.write(f"{datetime.now()} - {text}\n")

@app.post("/query", response_model=QueryResponse)
def query_system(req: QueryRequest):
    # SAFE handling of optional creds
    aws_creds = req.aws_credentials.dict() if req.aws_credentials else None

    result = route_query(req.query, aws_creds)

    log_event(f"QUERY: {req.query} | RESULT: {result}")
    return result
