from pydantic import BaseModel
from typing import Dict, Any, Optional

class SlotValor(BaseModel):
    value: Any
    conf: float

class NLUResultado(BaseModel):
    intention: str
    slots: Dict[str, SlotValor]
    text_span: str