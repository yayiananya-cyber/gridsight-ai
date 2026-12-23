from typing import Literal
from pydantic import BaseModel,Field

Difficulty=Literal["easy","medium","hard","expert"]
class GenerateRequest(BaseModel):
    seed:int|None=Field(default=None,ge=0,le=2147483647)
    difficulty:Difficulty="medium"
class DatasetRequest(BaseModel):
    seed:int=Field(default=1000,ge=0,le=2147483000)
    count:int=Field(default=20,ge=1,le=100)
class EvaluateRequest(BaseModel):
    challenge_ids:list[str]=Field(min_length=1,max_length=100)
    model_id:str
class SaveRequest(BaseModel):
    saved:bool

