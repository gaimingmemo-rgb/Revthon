"""
Revthon Standard Library // Net
===============================
Fast networking, HTTP client, and download utilities.
"""

import urllib.request
import urllib.parse
import json

def get(url: str, headers: dict = None) -> str:
    req = urllib.request.Request(url, headers=headers or {"User-Agent": "Revthon/1.0"})
    with urllib.request.urlopen(req) as resp:
        return resp.read().decode('utf-8')

def get_json(url: str, headers: dict = None):
    data = get(url, headers=headers)
    return json.loads(data)

def post_json(url: str, data: dict, headers: dict = None) -> str:
    body = json.dumps(data).encode('utf-8')
    h = headers or {}
    h["Content-Type"] = "application/json"
    h["User-Agent"] = "Revthon/1.0"
    req = urllib.request.Request(url, data=body, headers=h)
    with urllib.request.urlopen(req) as resp:
        return resp.read().decode('utf-8')

def download_file(url: str, dest_path: str):
    urllib.request.urlretrieve(url, dest_path)
