from pydantic import BaseModel
from typing import Dict

class ConversionResponse(BaseModel):
    process_id: str
    formats: Dict[str, str]
    
class ErrorResponse(BaseModel):
    detail: str
