import json
import re
from decimal import Decimal,InvalidOperation

def normalize(value):
    return " ".join(str(value).strip().casefold().split()).strip(" .")

def exact_match(expected,response):
    return expected==response

def normalized_match(expected,response):
    return normalize(expected)==normalize(response)

def route_tokens(value):
    if isinstance(value,list): return [normalize(x) for x in value]
    s=str(value).strip()
    try:
        parsed=json.loads(s)
        if isinstance(parsed,list): return route_tokens(parsed)
    except (ValueError,TypeError): pass
    for separator in ("→","->","|"):
        s=s.replace(separator,",")
    return [normalize(x) for x in s.split(",") if x.strip()]

def score(expected,response,fmt):
    if response is None: return False
    if fmt=="number":
        try: return Decimal(str(expected))==Decimal(str(response).strip())
        except InvalidOperation: return False
    if fmt=="route": return route_tokens(expected)==route_tokens(response)
    return normalized_match(expected,response)

