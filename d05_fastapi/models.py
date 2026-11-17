from pydantic import BaseModel

class RecordIn(BaseModel):
    amount:float
    note:str = ""