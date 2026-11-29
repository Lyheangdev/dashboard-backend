from dataclasses import dataclass
from typing import Callable

from sqlalchemy.ext.asyncio import AsyncSession


@dataclass(frozen=True, slots=True)
class DependencySpec:
    name: str
    depency_type: type
    factory: Callable[[AsyncSession], object]


@dataclass(frozen=True)
class Registration:
    handler: type
