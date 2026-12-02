import os
import pytest
from db import get_connection
from check_database import EXPECTED_COLUMNS, EXPECTED_STATUSES

pytestmark = [pytest.mark.integration, pytest.mark.skipif(os.getenv('PILLPILOT_TEST_DATABASE') != '1', reason='Databasekontrol er opt-in')]

@pytest.fixture
def connection():
    """Opretter en skrivebeskyttet databaseforbindelse til integrationstests."""
    with get_connection() as conn:
        conn.execute('SET TRANSACTION READ ONLY')
        yield conn

def test_database_connection(connection):
    """Kontrollerer, at databasen kan besvare en simpel forespørgsel."""
    assert connection.execute('SELECT 1 AS ok').fetchone()['ok'] == 1

@pytest.mark.parametrize('table', EXPECTED_COLUMNS)
def test_table_columns(connection, table):
    """Kontrollerer, at tabellens kolonner svarer til de forventede kolonner."""
    rows = connection.execute("SELECT column_name FROM information_schema.columns WHERE table_schema = 'public' AND table_name = %s ORDER BY ordinal_position", (table,)).fetchall()
    assert tuple(row['column_name'] for row in rows) == EXPECTED_COLUMNS[table]

def test_expected_statuses(connection):
    """Kontrollerer, at databasen indeholder præcis de forventede udleveringsstatusser."""
    assert {row['kode'] for row in connection.execute('SELECT kode FROM public.udleveringsstatus').fetchall()} == EXPECTED_STATUSES
