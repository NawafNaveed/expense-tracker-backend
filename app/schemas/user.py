from pydantic import BaseModel, EmailStr, Field

class UserSignup(BaseModel):
    name: str = Field(min_length=2,max_length=50)
    email: EmailStr
    password: str = Field(min_length=8, max_length=100)

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class UserUpdate(BaseModel):
    name: str = Field(min_length=2,max_length=50)

class UserResponse(BaseModel):
    id: int
    name: str
    email: EmailStr
    class Config:
        from_attributes = True