import re
import unicodedata
from urllib.parse import urlsplit


HOST_LABEL = re.compile(r"[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?", re.ASCII)
BLOCKED = ("local", "localhost", "test", "example", "invalid", "onion", "internal", "home.arpa")
REVISION = re.compile(r'"rev-[1-9][0-9]*"', re.ASCII)


def normalize_url(value):
    if (not isinstance(value, str) or "\\" in value
            or any(char.isspace() or unicodedata.category(char).startswith("C") for char in value)):
        raise ValueError("Invalid HTTPS URL")
    parsed = urlsplit(value)
    if any(re.search(r"%(?![0-9a-fA-F]{2})", part) for part in (parsed.path, parsed.query)):
        raise ValueError("Invalid URL escape")
    authority = parsed.netloc
    if parsed.scheme != "https" or not authority.isascii():
        raise ValueError("Invalid HTTPS URL")
    host, colon, port = authority.lower().partition(":")
    labels = host.split(".")
    if (len(host) > 253 or len(labels) < 2 or (colon and port != "443")
            or not all(HOST_LABEL.fullmatch(label) and not label.startswith("xn--") for label in labels)
            or labels[-1].isdigit() or re.fullmatch(r"0x[0-9a-f]*", labels[-1])
            or any(host == suffix or host.endswith("." + suffix) for suffix in BLOCKED)):
        raise ValueError("Invalid HTTPS URL")
    # Reject browser dot-segment rewriting instead of silently changing the path.
    if any(re.sub(r"%2e", ".", segment, flags=re.IGNORECASE) in {".", ".."}
           for segment in parsed.path.split("/")):
        raise ValueError("Invalid URL path")
    original = value.split("#", 1)[0]
    normalized = f"https://{host}{parsed.path or '/'}"
    if "?" in original:
        normalized += "?" + parsed.query
    if len(normalized) > 2048:
        raise ValueError("URL is too long")
    return normalized


def fields(data, *, create=False):
    if (not isinstance(data, dict) or not data or set(data) - {"title", "url", "notes"}
            or create and not {"title", "url"} <= set(data)):
        raise ValueError("Invalid fields")
    result = {}
    for key, value in data.items():
        if not isinstance(value, str) or "\x00" in value:
            raise ValueError("Invalid field")
        value.encode("utf-8", errors="strict")
        if key == "url":
            result[key] = normalize_url(value)
        elif key == "title":
            if not value.strip() or len(value) > 200:
                raise ValueError("Invalid title")
            result[key] = value.strip()
        else:
            if len(value) > 2000:
                raise ValueError("Invalid notes")
            result[key] = value
    return result
