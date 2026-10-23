URL = "https://prod-api.micro1.ai/api/v1/job/portal"

# The API rejects limit > 100, so we page through the results.
MAX_PAGE_LIMIT = 100

DEFAULT_PAYLOAD = {
    "action": "get_all_jobs",
    "filters": {"type": ["EXPERT"]},
}

DEFAULT_HEADERS = {
    "Accept": "*/*",
    "Accept-Language": "en-GB,en-US;q=0.9,en;q=0.8",
    "Content-Type": "application/json",
    "Origin": "https://www.micro1.ai",
    "Referer": "https://www.micro1.ai/",
    "User-Agent": (
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/155.0.0.0 Safari/537.36"
    ),
    "Sec-Fetch-Dest": "empty",
    "Sec-Fetch-Mode": "cors",
    "Sec-Fetch-Site": "same-site",
}

DEFAULT_DEVICE = "Galaxy_S25_Ultra"
