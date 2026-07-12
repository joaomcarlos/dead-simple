from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Infrastructure settings; business modules do not read the environment."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_prefix="PAYMENTS_",
        extra="ignore",
        frozen=True,
    )

    kafka_url: str = Field(default="localhost:9092", min_length=1)
    rabbit_url: str = Field(
        default="amqp://guest:guest@localhost:5672/",
        min_length=1,
    )
    rabbit_specification_url: str = Field(
        default="amqp://localhost:5672/",
        min_length=1,
    )
