from pydantic import BaseModel, ConfigDict
from typing import Literal



class TicketClassification(BaseModel):
    model_config = ConfigDict(extra="forbid") #To reject unexpected fields
    category : Literal["Application", "Network", "Hardware", "Access", "Other"]
    priority : Literal["Low", "Medium", "High", "Critical"]
    needs_human : bool
    is_valid_ticket : bool #Indicates whether the input is a valid IT support request
    rejection_reason: str #Explains why an invalid ticket was rejected