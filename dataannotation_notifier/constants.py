BASE_URL = "https://www.dataannotation.tech"

# The home page server-renders every role card (the "Show more" button only reveals hidden ones),
# so there is no API to call: we parse the HTML.
URL = BASE_URL + "/"

DEFAULT_HEADERS = {
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    "Accept-Language": "en-US,en;q=0.9",
    "User-Agent": (
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/155.0.0.0 Safari/537.36"
    ),
}

DEFAULT_DEVICE = "Galaxy_S25_Ultra"
