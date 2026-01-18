import requests
from django.http import HttpResponseForbidden
from django.core.cache import cache
from ipware import get_client_ip
from .models import RequestLog, BlockedIP

class IPMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        ip, _ = get_client_ip(request)
        if not ip:
            return self.get_response(request)

        # Task 1: Blacklist check
        if BlockedIP.objects.filter(ip_address=ip).exists():
            return HttpResponseForbidden("Access Denied")

        # Task 2: Geolocation with 24h caching
        geo_cache_key = f"geo_{ip}"
        geo_data = cache.get(geo_cache_key)
        
        if not geo_data:
            try:
                response = requests.get(f"http://ip-api.com/json/{ip}").json()
                geo_data = {"city": response.get("city"), "country": response.get("country")}
                cache.set(geo_cache_key, geo_data, 86400)
            except:
                geo_data = {"city": "Unknown", "country": "Unknown"}

        # Task 0: Log request
        RequestLog.objects.create(
            ip_address=ip, 
            path=request.path, 
            city=geo_data.get("city"), 
            country=geo_data.get("country")
        )

        return self.get_response(request)
