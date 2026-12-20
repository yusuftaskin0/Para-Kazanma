"""Configuration checks for independent model-confidence filtering."""
import os
import unittest
from unittest.mock import patch

from scripts.engine.config import EngineConfig
from scripts.engine.errors import ConfigurationError


class PickProbabilityConfigTests(unittest.TestCase):
    def test_default_pick_threshold_is_70_percent(self):
        with patch.dict(os.environ, {}, clear=True):
            self.assertEqual(EngineConfig.from_env().min_pick_probability, 0.70)

    def test_explicit_higher_threshold_is_supported(self):
        with patch.dict(os.environ, {"ENGINE_MIN_PICK_PROBABILITY": "0.85"}, clear=True):
            self.assertEqual(EngineConfig.from_env().min_pick_probability, 0.85)

    def test_threshold_cannot_be_lowered_below_70_percent(self):
        with patch.dict(os.environ, {"ENGINE_MIN_PICK_PROBABILITY": "0.69"}, clear=True):
            with self.assertRaises(ConfigurationError):
                EngineConfig.from_env()

    def test_threshold_cannot_exceed_one(self):
        with patch.dict(os.environ, {"ENGINE_MIN_PICK_PROBABILITY": "1.01"}, clear=True):
            with self.assertRaises(ConfigurationError):
                EngineConfig.from_env()


if __name__ == "__main__":
    unittest.main()
