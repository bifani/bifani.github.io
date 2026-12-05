"""Best-effort public credential URL reachability; not proof of ownership."""
from concurrent.futures import ThreadPoolExecutor
from urllib.error import HTTPError, URLError
from urllib.parse import urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener

from scripts.validate_profile import load_profile

HOSTS = {"learn.microsoft.com", "digitalcredentials.aigproexcellence.com",
         "www.coursera.org", "coursera.org", "www.futurelearn.com", "futurelearn.com"}


def allowed(url):
    parsed = urlsplit(url)
    return parsed.scheme == "https" and parsed.hostname in HOSTS and not parsed.username


class SafeRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        if not allowed(newurl):
            raise URLError("redirect to an unapproved host")
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def probe(cert):
    if not allowed(cert["url"]):
        return f"{cert['issuer']} — {cert['name']}: unapproved URL"
    try:
        opener = build_opener(SafeRedirect())
        request = Request(cert["url"], headers={"User-Agent": "Mozilla/5.0"})
        with opener.open(request, timeout=12) as response:
            path = urlsplit(response.geturl()).path.lower()
            note = "authentication redirect" if any(word in path for word in ("login", "signin", "sign-in")) else "reachable; validity unverified"
            status = f"HTTP {response.status}, {note}"
    except HTTPError as exc:
        status = f"HTTP {exc.code}, verification inconclusive"
    except (URLError, TimeoutError, OSError) as exc:
        status = f"unreachable from runner ({type(exc).__name__})"
    return f"{cert['issuer']} — {cert['name']}: {status}"


def main():
    certs = load_profile()["certifications"]
    with ThreadPoolExecutor(max_workers=6) as pool:
        for result in pool.map(probe, certs):
            print(result)


if __name__ == "__main__":
    main()
