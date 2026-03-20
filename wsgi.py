"""
WSGI entry point for production (Render, gunicorn, etc.).
"""
import logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s [%(levelname)s] %(message)s'
)

from main_app import create_app

app = create_app('production')

if __name__ == '__main__':
    app.run(debug=False)