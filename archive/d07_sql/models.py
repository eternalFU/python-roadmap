from pydantic import BaseModel


class RecordIn(BaseModel):
    amount : float
    note : str = ""
    category_id : int | None = None

class RecordPatch(BaseModel):
    amount : float|None = None
    note : str|None = None
    category_id : int | None = None

class RecordBulkIn(BaseModel):
    items : list[RecordIn]