import pytest

from app.grades import average, gpa, is_pass, letter_grade


@pytest.mark.parametrize("marks, expected", [
    (100, "A"), (85, "A"), (84.9, "B"),
    (70, "B"), (60, "C"), (50, "D"),
    (49, "F"), (0, "F"),
])
def test_letter_grade_boundaries(marks, expected):
    assert letter_grade(marks) == expected


@pytest.mark.parametrize("bad", [-1, 101])
def test_letter_grade_rejects_out_of_range(bad):
    with pytest.raises(ValueError):
        letter_grade(bad)


def test_average():
    assert average([80, 90, 70]) == 80.0


def test_average_empty_list():
    with pytest.raises(ValueError):
        average([])


def test_gpa_weighted_by_credit_hours():
    assert gpa([(90, 3), (65, 1)]) == 3.5


def test_gpa_zero_credits():
    with pytest.raises(ValueError):
        gpa([])


def test_pass_below_boundary():
    assert is_pass(49.9) is False


def test_pass_exact_boundary():
    assert is_pass(50) is True


def test_pass_maximum_marks():
    assert is_pass(100) is True


def test_pass_minimum_marks():
    assert is_pass(0) is False


def test_pass_negative_marks():
    with pytest.raises(ValueError):
        is_pass(-1)


def test_pass_above_hundred():
    with pytest.raises(ValueError):
        is_pass(101)
