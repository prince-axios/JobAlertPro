URL = "https://prod-api.micro1.ai/api/v1/job/portal"

# The API rejects limit > 100, so we page through the results.
MAX_PAGE_LIMIT = 100

DEFAULT_PAYLOAD = {
    "action": "get_all_jobs",
    "filters": {"type": ["EXPERT"]},
}

DEFAULT_HEADERS = {
    "Accept": "*/*",
    "Content-Type": "application/json",
    "Origin": "https://www.micro1.ai",
    "Referer": "https://www.micro1.ai/",
    "User-Agent": "Mozilla/5.0",
}

DEFAULT_DEVICE = "Galaxy_S25_Ultra"
