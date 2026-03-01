URL = "https://developers.turing.com/api/jobs/all"

PUSHOVER_TITLE_MAX_CHARS = 250
PUSHOVER_MESSAGE_MAX_CHARS = 1024

DEFAULT_PAYLOAD = {
    "searchQuery": "",
    "expertise": [],
    "location": [],
    "pageNumber": 1,
    "pageSize": 1000,
    "sortingCriteria": "",
}

DEFAULT_HEADERS = {
    "Accept": "application/json, text/plain, */*",
    "Content-Type": "application/json",
    # Often helpful to match browser calls:
    "Origin": "https://developers.turing.com",
    "Referer": "https://developers.turing.com/jobs",
    "User-Agent": "Mozilla/5.0",
    "Currenturl": "https://developers.turing.com/jobs",
}

