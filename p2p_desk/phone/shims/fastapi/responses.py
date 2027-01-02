import json


class Response:
    def __init__(self, content="", status_code=200, media_type="", headers=None):
        self.text, self.status_code = content, status_code


class JSONResponse(Response):
    def __init__(self, content, status_code=200, **_):
        super().__init__(json.dumps(content, ensure_ascii=False, separators=(",", ":"), allow_nan=False), status_code)


class FileResponse(Response): pass
class RedirectResponse(Response): pass
