FRAME_ANCESTORS = "frame-ancestors 'self' https://web.telegram.org https://*.telegram.org"


class TelegramFrameMiddleware:
    """Allow the storefront inside Telegram Web's Mini App iframe; the admin stays non-frameable.

    Must sit above XFrameOptionsMiddleware in MIDDLEWARE so it sees the response after that one.
    """

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)
        if not request.path.startswith("/admin/"):
            if "X-Frame-Options" in response:
                del response["X-Frame-Options"]
            response["Content-Security-Policy"] = FRAME_ANCESTORS
        return response
