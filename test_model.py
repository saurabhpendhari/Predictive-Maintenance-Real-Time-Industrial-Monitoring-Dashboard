import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from train_model import make_training_data, FEATURES


def test_training_data_shape_and_labels():
    X, y = make_training_data(n=500, seed=7)
    assert X.shape == (500, len(FEATURES))
    assert set(y.tolist()) == {0, 1}
    assert X.min() > 0
