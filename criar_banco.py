from comunidade_impressionadora.models import Usuario
from comunidade_impressionadora import app, database


with app.app_context():
    database.create_all()
