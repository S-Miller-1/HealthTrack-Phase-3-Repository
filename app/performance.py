"""Compression for public dashboard assets."""

from starlette.middleware.gzip import GZipMiddleware

PUBLIC_ASSETS = frozenset({
    "/dashboard/assets/style.css",
    "/dashboard/assets/live.js",
})


class PublicAssetCompression:
    def __init__(self, app):
        self.app = app
        self.compressed = GZipMiddleware(
            app, minimum_size=256, compresslevel=5
        )

    async def __call__(self, scope, receive, send):
        if (
            scope["type"] == "http"
            and scope.get("method") == "GET"
            and scope.get("path") in PUBLIC_ASSETS
        ):
            await self.compressed(scope, receive, send)
        else:
            await self.app(scope, receive, send)
