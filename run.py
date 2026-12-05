"""Development entry point.

Run with: python run.py

For a real deployment use a production server such as waitress or gunicorn
behind HTTPS rather than the built in development server.
"""

import os

from app import create_app

app = create_app()

if __name__ == "__main__":
    port = int(os.environ.get("PORT", "5000"))
    app.run(debug=True, port=port)
