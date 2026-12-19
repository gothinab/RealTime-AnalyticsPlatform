from __future__ import annotations

from dataclasses import dataclass
from functools import lru_cache
from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class ClickHouseSettings(BaseSettings):
    model_config = SettingsConfigDict(
        env_prefix="CLICKHOUSE_",
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
        case_sensitive=False,
    )

    host: str = Field(default="localhost", description="Хост ClickHouse")
    port: int = Field(default=8123, ge=1, le=65535, description="HTTP-порт")
    database: str = Field(default="shop", description="Имя базы данных")
    user: str = Field(default="default", description="Пользователь")
    password: str = Field(default="", description="Пароль")


class GeneratorSettings(BaseSettings):
    model_config = SettingsConfigDict(
        env_prefix="GENERATOR_",
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
        case_sensitive=False,
    )

    # --- Генерация заказов --------------------------------------------

    orders_per_second: float = Field(
        default=100.0,
        gt=0,
        description="Интенсивность генерации заказов в секунду",
    )

    batch_size: int = Field(
        default=1000,
        ge=1,
        description="Количество записей в одном батче",
    )

    interval_seconds: float = Field(
        default=1.0,
        gt=0,
        description="Интервал между батчами в секундах",
    )

    seed: int = Field(
        default=42,
        description="Seed для воспроизводимости генерации",
    )

    # --- Справочники --------------------------------------------------

    customers_count: int = Field(
        default=1000,
        ge=1,
        description="Количество клиентов",
    )

    products_count: int = Field(
        default=100,
        ge=1,
        description="Количество товаров",
    )

    cities: str = Field(
        default="Vladivostok,Moscow,Kazan,Sochi,Irkutsk",
        description="Города покупателей через запятую",
    )

    @property
    def city_list(self) -> list[str]:
        return [
            city.strip()
            for city in self.cities.split(",")
            if city.strip()
        ]

    # --- Временная динамика -------------------------------------------

    trend_growth_per_day: float = Field(
        default=0.0,
        ge=-1.0,
        description="Изменение интенсивности заказов за день",
    )

    daytime_multiplier: float = Field(
        default=1.5,
        gt=0,
        description="Множитель интенсивности в дневное время",
    )

    night_multiplier: float = Field(
        default=0.3,
        gt=0,
        description="Множитель интенсивности в ночное время",
    )

    # --- Аномалии -----------------------------------------------------

    anomaly_probability: float = Field(
        default=0.02,
        ge=0.0,
        le=1.0,
        description="Вероятность аномалии на один заказ",
    )

    anomaly_strength: float = Field(
        default=3.0,
        ge=0.0,
        description="Множитель силы аномалии",
    )

    # --- Логирование --------------------------------------------------

    log_level: str = Field(
        default="INFO",
        description="Уровень логирования",
    )

    # --- Retry: устойчивость к отказам БД ----------------------------

    retry_max_attempts: int = Field(
        default=5,
        ge=1,
        description="Максимальное количество попыток записи",
    )

    retry_base_delay_seconds: float = Field(
        default=0.5,
        ge=0.0,
        description="Начальная задержка перед повторной попыткой",
    )

    retry_max_delay_seconds: float = Field(
        default=30.0,
        ge=0.0,
        description="Максимальная задержка между попытками",
    )

    retry_backoff_factor: float = Field(
        default=2.0,
        ge=1.0,
        description="Коэффициент экспоненциального увеличения задержки",
    )

    # --- Graceful shutdown --------------------------------------------

    shutdown_timeout_seconds: float = Field(
        default=30.0,
        ge=0.0,
        description="Время ожидания завершения генератора",
    )


@dataclass(frozen=True, slots=True)
class Settings:
    generator: GeneratorSettings
    clickhouse: ClickHouseSettings


@lru_cache
def get_settings() -> Settings:
    return Settings(
        generator=GeneratorSettings(),
        clickhouse=ClickHouseSettings(),
    )
