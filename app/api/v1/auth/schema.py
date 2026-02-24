from pydantic import BaseModel, EmailStr

class UserCreate(BaseModel):
    email: EmailStr
    display_name: str
    password: str

class UserResponseData(BaseModel):
    id: int
    email: EmailStr
    display_name: str

    class Config:
        from_attributes = True

class Token(BaseModel):
    access_token: str
    token_type: str
