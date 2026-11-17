from pydantic import BaseModel

class RecordIn(BaseModel):
    amount : float
    note : str = ""

class RecordPatch(BaseModel):
    amount : float|None = None
    note : str|None = None