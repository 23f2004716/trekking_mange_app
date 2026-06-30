from flask import Flask  

from flask_migrate import Migrate
from db import db
from config import Config

app = Flask(__name__)
app.config.from_object(Config)

db.init_app(app)

migrate = Migrate(app, db)

with app.app_context():
    from models import *


if __name__ == '__main__':
    app.run(debug=True)
