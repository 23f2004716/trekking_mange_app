from flask import Flask

from flask_migrate import Migrate
from db import db
from config.config import Config

from routes.main import main
from routes.auth import auth
from routes.admin import admin
from routes.staff import staff 
from routes.trek import user

app = Flask(__name__)
app.config.from_object(Config)

db.init_app(app)

migrate = Migrate(app, db)

app.register_blueprint(main)
app.register_blueprint(auth)
app.register_blueprint(admin)
app.register_blueprint(staff)
app.register_blueprint(user)     

with app.app_context():
    from models import *

if __name__ == '__main__':
    app.run(debug=True)