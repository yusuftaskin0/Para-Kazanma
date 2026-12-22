"""Sport-specific deterministic prediction models for V8.0."""
from .football import FootballPredictionModel
from .basketball import BasketballPredictionModel
from .common import ModelPrediction

__all__ = ["FootballPredictionModel", "BasketballPredictionModel", "ModelPrediction"]
