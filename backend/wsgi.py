"""
WSGI entry point for RAG data collection service.
"""
from app.routes import create_app

app = create_app()

if __name__ == "__main__":
    from app.config import settings
    app.run(host="0.0.0.0", port=settings.port, debug=True)