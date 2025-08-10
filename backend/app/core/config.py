from pydantic_settings import BaseSettings
from pydantic import Field
from typing import List, Optional
import os


class Settings(BaseSettings):
    gemini_api_key: Optional[str] = Field(default=None, alias="GEMINI_API_KEY")
    github_token: Optional[str] = Field(default=None, alias="GITHUB_TOKEN")
    backend_port: int = Field(default=8000, alias="BACKEND_PORT")
    allowed_origins: List[str] = Field(default=["http://localhost:5173"])

    class Config:
        env_file = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), ".env")
        env_file_encoding = "utf-8"
        case_sensitive = False


settings = Settings()  # type: ignore[arg-type]
