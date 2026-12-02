import pytest
from password_validation import validate_password

@pytest.mark.parametrize('password', ['Abcdefghijk1', 'Æbcdefghijk1', 'Aa1' + 'x'*125])
def test_valid_password(password):
    """Kontrollerer, at gyldige adgangskoder accepteres."""
    assert validate_password(password) is None

@pytest.mark.parametrize('password', ['Abcdefghij1', 'abcdefghijk1', 'ABCDEFGHIJK1', 'Abcdefghijkl', 'Aa1'+'x'*126, '', None])
def test_invalid_password(password):
    """Kontrollerer, at ugyldige adgangskoder medfører ValueError."""
    with pytest.raises(ValueError):
        validate_password(password)
