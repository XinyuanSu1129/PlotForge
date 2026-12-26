"""Actionable, JSON-serializable input errors for humans and reasoning models."""
class _Diagnostic:
    def __init__(self, method, parameter, expected, actual, suggestion, *, detail=None):
        self.method = str(method)
        self.parameter = str(parameter)
        self.expected = str(expected)
        self.actual = str(actual)
        self.suggestion = str(suggestion)
        self.detail = str(detail) if detail else None
        text = f"{self.method}: 参数 {self.parameter}；期望 {self.expected}；实际 {self.actual}；建议 {self.suggestion}"
        if detail:
            text += f"；{detail}"
        super().__init__(text)

    def as_dict(self):
        return dict(method=self.method, parameter=self.parameter, expected=self.expected,
                    actual=self.actual, suggestion=self.suggestion, message=str(self),
                    error_type=type(self).__name__)


class ParameterError(_Diagnostic, ValueError):
    """A value or data shape violates a PlotForge input constraint."""


class ParameterTypeError(_Diagnostic, TypeError):
    """A parameter name, missing parameter, or value type is invalid."""
