from slowapi import Limiter
from slowapi.util import get_remote_address

# Create a global limiter instance
# - key_func: identifies clients by their IP address
# - default_limits: applies to ALL routes unless overridden
# - storage_uri: "memory://" for in-memory storage (use "redis://localhost:6379" for production)

limiter = Limiter(
    key_func=get_remote_address,
    default_limits=["100/minute"],   # Global default: 100 requests per minute per IP
    storage_uri="memory://",          # In-memory store (switch to Redis for production)
)
