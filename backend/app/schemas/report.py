"""The common report response: { title, period, columns, rows, chart }."""

from datetime import date
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

Cell = str | int | float | None


class PeriodOut(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    start: date = Field(serialization_alias="from")
    end: date = Field(serialization_alias="to")


class ColumnOut(BaseModel):
    key: str
    title: str


class SeriesOut(BaseModel):
    key: str
    title: str
    kind: Literal["line", "bar"]


class ChartOut(BaseModel):
    x_key: str
    series: list[SeriesOut]
    points: list[dict[str, Cell]]


class ReportOut(BaseModel):
    title: str
    period: PeriodOut
    columns: list[ColumnOut]
    rows: list[dict[str, Cell]]
    chart: ChartOut
