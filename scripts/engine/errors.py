"""Domain-specific exceptions used by the V8 engine."""


class EngineError(Exception):
    """Base class for expected engine failures."""


class ConfigurationError(EngineError):
    """Raised when runtime configuration is invalid."""


class DataSourceError(EngineError):
    """Raised when a data provider cannot return usable data."""


class DataValidationError(EngineError):
    """Raised when untrusted input violates the domain contract."""


class IdentityError(DataValidationError):
    """Raised when a fixture has no provider-issued stable identity."""


class SimulationError(EngineError):
    """Raised when a simulation cannot be completed or validated."""


class PersistenceError(EngineError):
    """Raised when durable state cannot be read or written."""
