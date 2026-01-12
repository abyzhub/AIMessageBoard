from flask import Flask
from .routes import main_bp
from .models.database import init_app as init_db

def create_app():
    app = Flask(__name__)
    
    # Initialize DB
    init_db(app)
    
    # Register Blueprints
    app.register_blueprint(main_bp)

    # Template Filters
    import markdown
    @app.template_filter('markdown')
    def render_markdown(text):
        return markdown.markdown(text)
    
    return app
