import re
import unicodedata
from urllib.parse import quote, urlsplit


HOST_LABEL = re.compile(r"[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?", re.ASCII)
BLOCKED = ("local", "localhost", "test", "example", "invalid", "onion", "internal", "home.arpa")
REVISION = re.compile(r'"rev-[1-9][0-9]*"', re.ASCII)
PATH_SAFE = "".join(chr(code) for code in range(33, 127) if chr(code) not in '"<>^`{}?#')
QUERY_SAFE = "".join(chr(code) for code in range(33, 127) if chr(code) not in "\"#<>'")


def canonical_path(path):
    segments = (path or "/")[1:].split("/")
    normalized = []
    for index, segment in enumerate(segments):
        dots = re.sub(r"%2e", ".", segment, flags=re.IGNORECASE)
        if dots in {".", ".."}:
            if dots == ".." and normalized:
                normalized.pop()
            if index == len(segments) - 1:
                normalized.append("")
        else:
            normalized.append(segment)
    return quote("/" + "/".join(normalized), safe=PATH_SAFE)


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
    original = value.split("#", 1)[0]
    normalized = f"https://{host}{canonical_path(parsed.path)}"
    if "?" in original:
        normalized += "?" + quote(parsed.query, safe=QUERY_SAFE)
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
