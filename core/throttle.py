from rest_framework.throttling import UserRateThrottle, AnonRateThrottle


class ProfileThrottle(UserRateThrottle):
    scope = "profile"

class ConnectionThrottle(UserRateThrottle):
    scope = "connection"