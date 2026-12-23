import os
import unittest
from unittest.mock import patch

from scripts.engine.config import EngineConfig
from scripts.engine.errors import ConfigurationError


class GeminiResearchConfigTests(unittest.TestCase):
    def test_research_defaults_are_bounded_and_enabled(self):
        with patch.dict(os.environ, {}, clear=True):
            config = EngineConfig.from_env()

        self.assertTrue(config.gemini_research_enabled)
        self.assertEqual(config.gemini_model, "gemini-3.5-flash-lite")
        self.assertEqual(config.gemini_research_batch_size, 8)
        self.assertEqual(config.gemini_research_max_requests, 100)
        self.assertEqual(config.gemini_research_cache_hours, 6)
        self.assertEqual(config.gemini_research_timeout_seconds, 12)

    def test_research_limits_can_be_explicitly_configured(self):
        values = {
            "GEMINI_MODEL": "gemini-3.5-flash-lite",
            "GEMINI_RESEARCH_ENABLED": "false",
            "GEMINI_RESEARCH_BATCH_SIZE": "4",
            "GEMINI_RESEARCH_MAX_REQUESTS": "50",
            "GEMINI_RESEARCH_CACHE_HOURS": "3",
            "GEMINI_RESEARCH_TIMEOUT_SECONDS": "8",
        }
        with patch.dict(os.environ, values, clear=True):
            config = EngineConfig.from_env()

        self.assertFalse(config.gemini_research_enabled)
        self.assertEqual(config.gemini_research_batch_size, 4)
        self.assertEqual(config.gemini_research_max_requests, 50)
        self.assertEqual(config.gemini_research_cache_hours, 3)
        self.assertEqual(config.gemini_research_timeout_seconds, 8)

    def test_research_enable_flag_rejects_unknown_values(self):
        with patch.dict(os.environ, {"GEMINI_RESEARCH_ENABLED": "sometimes"}, clear=True):
            with self.assertRaises(ConfigurationError):
                EngineConfig.from_env()

    def test_research_api_call_cap_cannot_exceed_200(self):
        with patch.dict(os.environ, {"GEMINI_RESEARCH_MAX_REQUESTS": "201"}, clear=True):
            with self.assertRaises(ConfigurationError):
                EngineConfig.from_env()

    def test_research_batch_timeout_and_cache_limits_are_validated(self):
        for name, value in (
            ("GEMINI_RESEARCH_BATCH_SIZE", "0"),
            ("GEMINI_RESEARCH_TIMEOUT_SECONDS", "61"),
            ("GEMINI_RESEARCH_CACHE_HOURS", "73"),
        ):
            with self.subTest(name=name):
                with patch.dict(os.environ, {name: value}, clear=True):
                    with self.assertRaises(ConfigurationError):
                        EngineConfig.from_env()


if __name__ == "__main__":
    unittest.main()
