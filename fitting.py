"""保留原有导入路径。具体实现按用途分组。"""

from .charts.fitting.polynomial_fitting import FittingPolynomialFitting
from .charts.fitting.univariate_fitting import FittingUnivariateFitting
from .charts.fitting.fitting_functional_after_fetching import FittingFittingFunctionalAfterFetching
from .charts.fitting.fitting_multiple_functional_after_fetching import (
    FittingFittingMultipleFunctionalAfterFetching,
)
from .charts.fitting.fitting_multiple_functional import FittingFittingMultipleFunctional
from .charts.fitting.fitting_multiple_according_model import FittingFittingMultipleAccordingModel


class Fitting(
    FittingPolynomialFitting,
    FittingUnivariateFitting,
    FittingFittingFunctionalAfterFetching,
    FittingFittingMultipleFunctionalAfterFetching,
    FittingFittingMultipleFunctional,
    FittingFittingMultipleAccordingModel,
):
    """兼容入口。"""
