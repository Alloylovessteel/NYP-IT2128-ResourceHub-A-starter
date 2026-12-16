"""Supplied test support. Temporary synthetic records only."""
from pathlib import Path
import pytest
from resourcehub.crypto import initialise_keys, load_document_cipher
from resourcehub.db import make_engine
from resourcehub.seed import initialise_database

NOW = 1800000000

@pytest.fixture
def database(tmp_path):
    private = tmp_path / 'private'
    initialise_keys(private)
    cipher = load_document_cipher(private)
    path = tmp_path / 'instance' / 'demo.db'
    # Stub only for DB/policy tests; real seed command uses Werkzeug scrypt.
    initialise_database(path, cipher, NOW, lambda _: 'test-only-password-placeholder')
    engine = make_engine(path)
    yield path, private, engine, cipher
    engine.dispose()

@pytest.fixture
def app(tmp_path):
    from werkzeug.security import generate_password_hash
    from resourcehub import create_app
    private = tmp_path / 'private'
    initialise_keys(private)
    db = tmp_path / 'instance' / 'test.db'
    initialise_database(db, load_document_cipher(private), NOW,
                        lambda p: generate_password_hash(p, method='scrypt'))
    app = create_app({'TESTING': True, 'DATABASE': str(db), 'PRIVATE_DIR': str(private), 'CLOCK': lambda: NOW})
    yield app
    app.extensions['resourcehub_engine'].dispose()

def login(app, name, password='Training123!'):
    client = app.test_client()
    client.get('/login')
    with client.session_transaction() as s:
        token = s['csrf']
    response = client.post('/login', data={'username':name,'password':password,'_csrf':token})
    return client, response

def post(client, path, data=None):
    client.get('/dashboard')
    with client.session_transaction() as s:
        token = s.get('csrf','')
    return client.post(path, data={**(data or {}),'_csrf':token})
