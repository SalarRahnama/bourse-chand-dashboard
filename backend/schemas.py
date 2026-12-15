from typing import Literal

from pydantic import BaseModel, ConfigDict


class Stock(BaseModel):
    symbol: str
    company: str
    company_en: str
    exchange: str
    instrument_id: str
    instrument_code: str
    start: str
    end: str
    sessions: int
    status: Literal["ok", "insufficient_data"]


class Project(BaseModel):
    snapshot: str
    version: str
    acquired: int
    evaluated: int
    predictors: int
    experiments: int
    figures: int
    macro: dict


class Forecast(BaseModel):
    model_config = ConfigDict(allow_inf_nan=False)
    symbol: str
    instrument_id: str
    last_completed_session: str
    model_version: str
    dataset_fingerprint: str
    source_timestamp_utc: str
    status: Literal["ok", "insufficient_data"]
    current_close_irr: float | None = None
    probability_up: float | None = None
    probability_non_up: float | None = None
    expected_return: float | None = None
    expected_price_irr: float | None = None
    direction_disagreement: bool | None = None
    classification_model: str | None = None
    regression_model: str | None = None
    historical: dict | None = None
    counts: list[int] | None = None
    minimum: list[int] | None = None
    message: str | None = None
    message_fa: str | None = None
