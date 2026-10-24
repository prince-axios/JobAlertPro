URL = "https://api.sme.careers/v1/jobs/paginated/open"

# The API rejects size > 100, so we page through the results.
MAX_PAGE_SIZE = 100

COUNTRY_CODE = "PK"

# The API has no per-job link; this is the site's own apply deep link (taken from its frontend code).
APPLY_URL = "https://sme.careers/apply/data-trainer/?jobPostingId={job_id}"

DEFAULT_HEADERS = {
    "Accept": "application/json",
    "Accept-Language": "en-US,en;q=0.9",
    "Content-Type": "application/json",
    "Origin": "https://sme.careers",
    "Referer": "https://sme.careers/",
    "User-Agent": (
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/155.0.0.0 Safari/537.36"
    ),
    "Sec-Fetch-Dest": "empty",
    "Sec-Fetch-Mode": "cors",
    "Sec-Fetch-Site": "same-site",
}

DEFAULT_DEVICE = "Galaxy_S25_Ultra"
