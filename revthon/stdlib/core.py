"""
Revthon Standard Library // Core
================================
Essential helper utilities, formatting, timers, hashing, and math.
"""

import time
import hashlib
import uuid
import json

def now() -> float:
    return time.time()

def sleep(seconds: float):
    time.sleep(seconds)

def format_bytes(bytes_count: int) -> str:
    for unit in ['B', 'KB', 'MB', 'GB', 'TB']:
        if bytes_count < 1024.0:
            return f"{bytes_count:.2f} {unit}"
        bytes_count /= 1024.0
    return f"{bytes_count:.2f} PB"

def md5(data: str) -> str:
    return hashlib.md5(data.encode('utf-8')).hexdigest()

def sha256(data: str) -> str:
    return hashlib.sha256(data.encode('utf-8')).hexdigest()

def new_id() -> str:
    return str(uuid.uuid4())

def to_json(obj, indent=2) -> str:
    return json.dumps(obj, indent=indent)

def parse_json(json_str: str):
    return json.loads(json_str)
