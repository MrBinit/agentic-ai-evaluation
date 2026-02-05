from functools import lru_cache
from pydantic import SecretStr, Field
from pydantic_settings import BaseSettings
from pydantic import ConfigDict


class SecretSettings(BaseSettings):
    azure_openai_api_keys: SecretStr = Field(alias="AZURE_OPENAI_API_KEY")

    model_config = ConfigDict(
        env_file = ".env",
        extra = "ignore"
    )



@lru_cache(maxsize=1)
def get_secrets() -> SecretSettings:
    return SecretSettings()
