from config.middleware import RenderIPMiddleware


def get_ip(request):
    return request.META['REMOTE_ADDR']


def test_ip_is_taken_from_cloudflare_header(rf):
    request = rf.get('/', REMOTE_ADDR='10.0.0.1', HTTP_CF_CONNECTING_IP='198.51.100.7')
    assert RenderIPMiddleware(get_ip)(request) == '198.51.100.7'


def test_ip_without_cloudflare_header(rf):
    request = rf.get('/', REMOTE_ADDR='10.0.0.1')
    assert RenderIPMiddleware(get_ip)(request) == '10.0.0.1'
