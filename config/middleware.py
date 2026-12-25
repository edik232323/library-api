class RenderIPMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        ip = request.META.get('HTTP_CF_CONNECTING_IP')
        if ip:
            request.META['REMOTE_ADDR'] = ip
        return self.get_response(request)
