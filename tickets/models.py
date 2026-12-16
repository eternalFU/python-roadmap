from typing import Literal

from pydantic import BaseModel, Field


class TicketIn(BaseModel):
    title: str = Field(min_length=1,max_length=100)
    content: str = Field(min_length=1)
    priority: Literal[1,2,3] = 1

class StatusIn(BaseModel):
    status: Literal[0,1,2]