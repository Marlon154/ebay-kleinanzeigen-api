"""Keep the browser on kleinanzeigen.de.

Callers can hand us arbitrary URLs. Without a check the API would fetch any
address it can reach, including other services on the same Docker network.
"""

import re
from urllib.parse import urlsplit

ALLOWED_DOMAIN = "kleinanzeigen.de"

# Matched against the whole netloc, not just the hostname: Python and Chromium
# disagree on inputs like "evil.example\@www.kleinanzeigen.de", so userinfo,
# backslashes and non-default ports are refused instead of interpreted.
_ALLOWED_NETLOC = re.compile(
    rf"(?:[a-z0-9-]+\.)*{re.escape(ALLOWED_DOMAIN)}(?::443)?", re.IGNORECASE
)


def is_allowed_url(url: str) -> bool:
    """True only for https URLs on kleinanzeigen.de or one of its subdomains."""
    try:
        parts = urlsplit(url)
    except ValueError:
        return False
    return parts.scheme == "https" and bool(_ALLOWED_NETLOC.fullmatch(parts.netloc))
