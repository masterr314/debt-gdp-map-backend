from flask import Flask
from flask_cors import CORS

from api import api
from api.utils import ensure_data


app = Flask(__name__)
CORS(
    app,
    resource={
        r"/*": {
            "origins": [
                'http://127.0.0.1:3000',
                'http://localhost:3000',
            ],
        },
    },
    supports_credentials=True
)


app.register_blueprint(api)

if __name__ == "__main__":
    ensure_data()
    app.run(debug=True, port=5000)
