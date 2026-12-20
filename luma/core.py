"""Canonical JSON, deterministic random streams and strict primitive validators."""
from __future__ import annotations
import hashlib, json, random, math
from fractions import Fraction
from itertools import permutations, product

class Invalid(ValueError):
    pass

def require(condition, message):
    if not condition:
        raise Invalid(message)

def canonical(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False)

def digest(value):
    return hashlib.sha256(canonical(value).encode()).hexdigest()

def stream(seed, *key):
    return random.Random(int(digest([seed, *key]), 16))

def rat(x):
    f = Fraction(x)
    return f"{f.numerator}/{f.denominator}"

def integer(x, lo, hi, name):
    require(type(x) is int and lo <= x <= hi, f"{name}: expected integer in [{lo},{hi}]")
    return x

def mapping(x, keys, name):
    require(type(x) is dict and set(x) == set(keys), f"{name}: expected keys {sorted(keys)}")
    return x

def array(x, lo, hi, name):
    require(type(x) is list and lo <= len(x) <= hi, f"{name}: expected array of length {lo}..{hi}")
    return x

def same(a,b):
    return canonical(a) == canonical(b)

def bits(n):
    return product((0,1), repeat=n)

def subsets(n):
    return ([i for i in range(n) if mask >> i & 1] for mask in range(1 << n))

def parse_json(text):
    def pairs(items):
        result = {}
        for k,v in items:
            require(k not in result, f"duplicate JSON key: {k}")
            result[k]=v
        return result
    def invalid_constant(x):
        raise Invalid(f"nonfinite JSON: {x}")
    def finite_float(x):
        v=float(x); require(math.isfinite(v),f'nonfinite JSON number: {x}'); return v
    def bounded_int(x):
        require(len(x.lstrip('-'))<=1024,'JSON integer digit budget exceeded');return int(x)
    return json.loads(text, object_pairs_hook=pairs, parse_constant=invalid_constant, parse_float=finite_float,parse_int=bounded_int)
