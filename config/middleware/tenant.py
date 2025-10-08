class TenantMiddleware:
    """
    Multi-tenant middleware - extracts tenant_id from X-Tenant-ID header.
    """
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        request.tenant_id = request.headers.get('X-Tenant-ID', 'default')
        return self.get_response(request)