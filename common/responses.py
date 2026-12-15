from flask import jsonify, make_response


def api_ok(payload, status: int = 200):
    return make_response(jsonify(payload), status)


def api_error(code: str, message: str, status: int = 400, fields: dict | None = None):
    body: dict = {'error': {'code': code, 'message': message}}
    if fields:
        body['error']['fields'] = fields
    return make_response(jsonify(body), status)
