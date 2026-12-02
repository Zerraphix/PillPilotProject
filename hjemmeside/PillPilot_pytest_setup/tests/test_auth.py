import importlib
import time
from unittest.mock import Mock
import pytest
from werkzeug.security import generate_password_hash

@pytest.fixture
def auth_module(monkeypatch):
    """Indlæser auth-modulet med en JWT-nøgle til test."""
    monkeypatch.setenv('JWT_SECRET_KEY', 'test-only-key-not-for-production-123456789')
    return importlib.import_module('auth')

@pytest.mark.parametrize('user_id', [1, 42])
def test_token_roundtrip(auth_module, user_id):
    """Kontrollerer, at en oprettet token kan aflæses til det oprindelige bruger-ID."""
    assert auth_module.read_token(auth_module.create_token(user_id)) == user_id

@pytest.mark.parametrize('user_id', [0, -1])
def test_token_invalid_id(auth_module, user_id):
    """Kontrollerer, at en token med et ugyldigt bruger-ID afvises."""
    assert auth_module.read_token(auth_module.create_token(user_id)) is None

def test_invalid_token(auth_module):
    """Kontrollerer, at en ugyldig token afvises."""
    assert auth_module.read_token('invalid.token.value') is None

def test_expired_token(auth_module, monkeypatch):
    """Kontrollerer, at en udløbet token afvises."""
    monkeypatch.setattr(auth_module, 'TOKEN_LIFETIME_SECONDS', -3600)
    assert auth_module.read_token(auth_module.create_token(1)) is None

@pytest.mark.parametrize('active,password,exists,accepted', [(True,'TestPassword123',True,True),(True,'wrong',True,False),(False,'TestPassword123',True,False),(True,'TestPassword123',False,False)])
def test_login(auth_module, monkeypatch, active, password, exists, accepted):
    """Kontrollerer login ved forskellige adgangskoder og brugertilstande."""
    user = {'kontaktperson_id': 1, 'aktiv': active}
    login = dict(user, password_hash=generate_password_hash('TestPassword123')) if exists else None
    monkeypatch.setattr(auth_module, 'get_login_kontaktperson', Mock(return_value=login))
    lookup = Mock(return_value=user)
    monkeypatch.setattr(auth_module, 'get_kontaktperson', lookup)
    result = auth_module.check_login(password, email='test@example.invalid')
    assert result == (user if accepted else None)
    assert lookup.call_count == int(accepted)

@pytest.mark.parametrize('active,exists', [(True,True),(False,True),(True,False)])
def test_verify_token(auth_module, monkeypatch, active, exists):
    """Kontrollerer, at en token kun godkendes for en eksisterende aktiv bruger."""
    user = {'kontaktperson_id':1,'aktiv':active} if exists else None
    monkeypatch.setattr(auth_module,'get_kontaktperson',Mock(return_value=user))
    assert auth_module.verify_token(auth_module.create_token(1)) == (user if active and exists else None)
