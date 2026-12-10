from flask import jsonify


def error_response(error, details, status_code):

    return jsonify({
        "error": error,
        "details": details,
        "status_code": status_code
    }), status_code