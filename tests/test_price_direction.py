from ml.price_direction import PriceDirectionModel


def test_price_direction_model_predicts_up_and_down() -> None:
    model = PriceDirectionModel()

    features = [[-2.0], [-1.0], [-0.5], [0.5], [1.0], [2.0]]
    targets = [0, 0, 0, 1, 1, 1]

    model.fit(features, targets)

    assert model.predict([[-1.5], [1.5]]) == [0, 1]
    assert model.predict_probability([[1.5]])[0] > 0.5