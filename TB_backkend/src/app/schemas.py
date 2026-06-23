from pydantic import BaseModel,Field


class RegisterRequest(BaseModel):
    username: str=Field(min_length=3)
    password: str=Field(min_length=6)


class LoginRequest(BaseModel):
    username: str
    password: str


class TypingSampleRequest(BaseModel):
    user_id: int=Field(gt=0)
    sample_json: str=Field(min_length=1)


class VerifyRequest(BaseModel):
    user_id: int
    sample_json: str