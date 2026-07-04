from .dashboard import dashboard_bp
from .hostelers import hostelers_bp
from .payments import payments_bp



def register_blueprints(app):

    app.register_blueprint(dashboard_bp)

    app.register_blueprint(hostelers_bp)

    app.register_blueprint(payments_bp)

  