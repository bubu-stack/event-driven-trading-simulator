from pathlib import Path

from data.loader import load_market_bars
from ml.pipeline import predict_price_direction, train_price_direction_model


def test_csv_data_flows_through_ml_pipeline() -> None:
    fixture_path = Path("data/fixtures/sample_ohlcv.csv")

    bars = load_market_bars(fixture_path)

    assert len(bars) == 3
    assert all(bar.symbol == "AAPL" for bar in bars)

    model = train_price_direction_model(bars)
    prediction = predict_price_direction(model, bars[-1])

    assert prediction in {0, 1}