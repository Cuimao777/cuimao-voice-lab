"""ASGI allowlist for the local probes. Set VOICE_LAB_TOKEN in the private environment."""

import os
import secrets


class Gate:
    def __init__(self, app, role="duplex"):
        self.app = app
        token = os.environ.get("VOICE_LAB_TOKEN", "")
        if len(token) < 32 or not token.isascii():
            raise RuntimeError("Set a fresh VOICE_LAB_TOKEN in the worker environment")
        self.expected = ("Bearer " + token).encode("ascii")
        self.role = role

    async def __call__(self, scope, receive, send):
        kind = scope["type"]
        if kind not in {"http", "websocket"}:
            return await self.app(scope, receive, send)
        credential = dict(scope.get("headers", [])).get(b"authorization", b"")
        route = (kind, scope.get("method"), scope["path"])
        allowed = (
            route == ("http", "GET", "/health")
            or route
            == {
                "tts": ("http", "POST", "/v1/audio/speech"),
                "asr": ("http", "POST", "/v1/audio/transcriptions"),
                "duplex": ("websocket", None, "/v1/realtime"),
            }[self.role]
        )
        if allowed and secrets.compare_digest(credential, self.expected):
            return await self.app(scope, receive, send)
        if kind == "websocket":
            return await send({"type": "websocket.close", "code": 1008})
        await send({"type": "http.response.start", "status": 403, "headers": []})
        return await send({"type": "http.response.body", "body": b""})


def studio():
    from sglang_omni.cli import app
    from sglang_omni.serve import launcher, openai_api

    original = openai_api.create_app
    role = os.environ["VOICE_LAB_ROLE"]
    if role not in ("tts", "asr"):
        raise ValueError("Expected tts or asr")

    def create(*args, **kwargs):
        server = original(*args, **kwargs)
        server.add_middleware(Gate, role=role)
        return server

    openai_api.register_voices = lambda app: None
    openai_api.create_app = launcher.create_app = create
    app()


if __name__ == "__main__":
    studio()
