from flask_admin.contrib.sqla import ModelView
from .extensions import admin, db
from .models import User, URL

def setup_admin(app):
    admin.init_app(app)
    admin.add_view(ModelView(User, db.session))
    admin.add_view(ModelView(URL, db.session))
