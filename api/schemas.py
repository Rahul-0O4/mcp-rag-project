from pydantic import BaseModel
from typing import Optional, Dict

class AWSCredentials(BaseModel):
    access_key: str
    secret_key: str
    session_token: Optional[str] = None

class QueryRequest(BaseModel):
    query: str
    aws_credentials: Optional[AWSCredentials] = None

class QueryResponse(BaseModel):
    route: str
    intent: str
    decision: dict
    message: str
    result: Optional[Dict] = None
