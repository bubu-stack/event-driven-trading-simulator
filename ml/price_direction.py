from collections.abc import Sequence

from sklearn.linear_model import LogisticRegression


class PriceDirectionModel:
    def __init__(self) -> None:
        self._classifier = LogisticRegression(
            max_iter=1000,
            random_state=0,
        )
        self._is_fitted = False

    def fit(
        self,
        features: Sequence[Sequence[float]],
        targets: Sequence[int],
    ) -> None:
        if len(features) == 0:
            raise ValueError("features must not be empty")
        if len(features) != len(targets):
            raise ValueError("features and targets must have equal lengths")
        if len(set(targets)) < 2:
            raise ValueError("targets must contain both classes")

        self._classifier.fit(features, targets)
        self._is_fitted = True

    def predict(self, features: Sequence[Sequence[float]]) -> list[int]:
        self._ensure_fitted()
        return [int(value) for value in self._classifier.predict(features)]

    def predict_probability(
        self,
        features: Sequence[Sequence[float]],
    ) -> list[float]:
        self._ensure_fitted()
        return [
            float(value)
            for value in self._classifier.predict_proba(features)[:, 1]
        ]

    def _ensure_fitted(self) -> None:
        if not self._is_fitted:
            raise RuntimeError("model must be fitted before prediction")