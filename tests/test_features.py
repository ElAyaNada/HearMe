import pytest

from app.features import normalize


def test_normalize_removes_minimum():
    coords = [0.5, 0.8, 0.6, 0.7] + [0.5, 0.8] * 19
    result = normalize(coords)
    assert len(result) == 42
    assert min(result[0::2]) == pytest.approx(0.0)
    assert min(result[1::2]) == pytest.approx(0.0)


def test_normalize_wrong_length():
    with pytest.raises(ValueError):
        normalize([0.1] * 10)


def test_experience_echec():
    assert 1 == 2
