from app import app

def test_xss_se_escapa():
    r = app.test_client().get('/', query_string={'input': '<script>alert(1)</script>'})
    assert b'<script>' not in r.data

def test_cabeceras_seguridad():
    r = app.test_client().get('/')
    assert 'Content-Security-Policy' in r.headers
