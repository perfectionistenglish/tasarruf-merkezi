import json
from datetime import datetime, timezone
from pathlib import Path
from urllib.error import URLError
from urllib.request import Request, urlopen

DATA_FILE = Path("data/live_prices.json")

FREE_SOURCES = {
    "tcmb_site": "https://www.tcmb.gov.tr/",
    "epdk_site": "https://www.epdk.gov.tr/",
    "btk_site": "https://www.btk.gov.tr/",
    "dask_site": "https://www.dask.gov.tr/",
}


def check_source(url: str, timeout: int = 8) -> dict:
    req = Request(
        url,
        headers={
            "User-Agent": "Mozilla/5.0 (compatible; TasarrufMerkeziBot/1.0)"
        },
    )
    try:
        with urlopen(req, timeout=timeout) as resp:
            return {
                "reachable": 200 <= resp.status < 400,
                "status_code": resp.status,
            }
    except (URLError, TimeoutError, Exception) as exc:
        return {
            "reachable": False,
            "error": str(exc)[:120],
        }


def main() -> None:
    if DATA_FILE.exists():
        data = json.loads(DATA_FILE.read_text(encoding="utf-8"))
    else:
        data = {"meta": {}, "categories": {}}

    now_iso = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    checks = {name: check_source(url) for name, url in FREE_SOURCES.items()}

    data.setdefault("meta", {})
    data["meta"]["platform"] = "tasarruf-merkezi"
    data["meta"]["currency"] = "TRY"
    data["meta"]["last_updated"] = now_iso
    data["meta"]["source_mode"] = "free_open_feeds_no_api_key"
    data["meta"]["source_checks"] = checks

    DATA_FILE.parent.mkdir(parents=True, exist_ok=True)
    DATA_FILE.write_text(
        json.dumps(data, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(f"Updated {DATA_FILE} at {now_iso}")


if __name__ == "__main__":
    main()
