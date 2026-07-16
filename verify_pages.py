import urllib.request

urls = [
    ("Home",        "http://127.0.0.1:8000/"),
    ("About",       "http://127.0.0.1:8000/about/"),
    ("Services",    "http://127.0.0.1:8000/services/"),
    ("Subsidies",   "http://127.0.0.1:8000/subsidies/"),
    ("Calculator",  "http://127.0.0.1:8000/calculator/"),
    ("Projects",    "http://127.0.0.1:8000/projects/"),
    ("Contact",     "http://127.0.0.1:8000/contact/"),
    ("Login",       "http://127.0.0.1:8000/auth/login/"),
    ("Register",    "http://127.0.0.1:8000/auth/register/"),
]

print("=" * 55)
print(" SPY ENERGY - Public Page Verification")
print("=" * 55)
ok = 0
fail = 0
for name, url in urls:
    try:
        resp = urllib.request.urlopen(url, timeout=5)
        code = resp.getcode()
        status = "OK" if code == 200 else f"WARN ({code})"
        print(f"  {name:12s} {url:45s} -> {status}")
        if code == 200:
            ok += 1
        else:
            fail += 1
    except Exception as e:
        print(f"  {name:12s} {url:45s} -> FAIL ({e})")
        fail += 1

print("-" * 55)
print(f"  Results: {ok} passed, {fail} failed out of {len(urls)} pages")
print("=" * 55)
