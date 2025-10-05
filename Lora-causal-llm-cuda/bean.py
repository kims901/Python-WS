from pydantic import BaseModel
from typing import List

class Record(BaseModel):
    question: str
    answer: str

class Response(BaseModel):
    generated: List[Record]