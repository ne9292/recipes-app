from dataclasses import dataclass

@dataclass
class UserDTO:
    id: int
    email: str
    role: str         # Admin / Uploader / Reader
    is_approved_uploader: bool