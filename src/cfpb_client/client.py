import time
from typing import Any

import pandas as pd
import requests


BASE_URL = (
    "https://www.consumerfinance.gov/"
    "data-research/consumer-complaints/search/api/v1/"
)


class CFPBClient:
    """Client for the CFPB Consumer Complaint Database API."""

    def __init__(
        self,
        timeout: int = 15,
        page_size: int = 25,
        max_retries: int = 3,
    ):
        self.timeout = timeout
        self.page_size = page_size
        self.max_retries = max_retries

    def _request(
        self,
        params: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Send a GET request to the CFPB complaint search API."""

        params = params or {}

        for attempt in range(self.max_retries):
            try:
                response = requests.get(
                    BASE_URL,
                    params=params,
                    timeout=self.timeout,
                )

                if response.status_code == 429:
                    if attempt < self.max_retries - 1:
                        time.sleep(2)
                        continue

                response.raise_for_status()
                return response.json()

            except requests.RequestException:
                if attempt == self.max_retries - 1:
                    raise

                time.sleep(1)

        raise RuntimeError("Request failed after maximum retries.")

    def search_complaints(
        self,
        company: str | None = None,
        product: str | None = None,
        issue: str | None = None,
        state: str | None = None,
        date_received_min: str | None = None,
        date_received_max: str | None = None,
        page_size: int | None = None,
    ) -> pd.DataFrame:
        """Search complaints using common CFPB filters."""

        params: dict[str, Any] = {
            "size": page_size or self.page_size,
        }

        if company:
            params["company"] = company

        if product:
            params["product"] = product

        if issue:
            params["issue"] = issue

        if state:
            params["state"] = state

        if date_received_min:
            params["date_received_min"] = date_received_min

        if date_received_max:
            params["date_received_max"] = date_received_max

        data = self._request(params=params)

        complaints = data.get("hits", {}).get("hits", [])

        rows = []

        for complaint in complaints:
            source = complaint.get("_source", {})

            rows.append(
                {
                    "complaint_id": source.get("complaint_id"),
                    "date_received": source.get("date_received"),
                    "product": source.get("product"),
                    "sub_product": source.get("sub_product"),
                    "issue": source.get("issue"),
                    "sub_issue": source.get("sub_issue"),
                    "company": source.get("company"),
                    "state": source.get("state"),
                    "zip_code": source.get("zip_code"),
                    "company_response": source.get(
                        "company_response"
                    ),
                    "timely_response": source.get(
                        "timely"
                    ),
                    "submitted_via": source.get(
                        "submitted_via"
                    ),
                }
            )

        df = pd.DataFrame(rows)

        if "date_received" in df.columns:
            df["date_received"] = pd.to_datetime(
                df["date_received"],
                errors="coerce",
            )

        return df

    def search_all_complaints(
        self,
        max_results: int = 100,
        **filters,
    ) -> pd.DataFrame:
        """Retrieve multiple pages of complaint search results."""

        all_rows = []
        offset = 0

        while len(all_rows) < max_results:
            current_size = min(
                self.page_size,
                max_results - len(all_rows),
            )

            params = {
                "size": current_size,
                "frm": offset,
            }

            params.update(
                {
                    key: value
                    for key, value in filters.items()
                    if value is not None
                }
            )

            data = self._request(params=params)

            complaints = data.get("hits", {}).get(
                "hits",
                [],
            )

            if not complaints:
                break

            for complaint in complaints:
                source = complaint.get("_source", {})

                all_rows.append(
                    {
                        "complaint_id": source.get(
                            "complaint_id"
                        ),
                        "date_received": source.get(
                            "date_received"
                        ),
                        "product": source.get(
                            "product"
                        ),
                        "sub_product": source.get(
                            "sub_product"
                        ),
                        "issue": source.get(
                            "issue"
                        ),
                        "sub_issue": source.get(
                            "sub_issue"
                        ),
                        "company": source.get(
                            "company"
                        ),
                        "state": source.get(
                            "state"
                        ),
                        "zip_code": source.get(
                            "zip_code"
                        ),
                        "company_response": source.get(
                            "company_response"
                        ),
                        "timely_response": source.get(
                            "timely"
                        ),
                        "submitted_via": source.get(
                            "submitted_via"
                        ),
                    }
                )

            offset += len(complaints)

            if len(complaints) < current_size:
                break

        df = pd.DataFrame(all_rows)

        if "date_received" in df.columns:
            df["date_received"] = pd.to_datetime(
                df["date_received"],
                errors="coerce",
            )

        return df

    def get_complaint(
        self,
        complaint_id: str | int,
    ) -> pd.DataFrame:
        """Retrieve one complaint by complaint ID."""

        url = f"{BASE_URL}{complaint_id}"

        response = requests.get(
            url,
            timeout=self.timeout,
        )

        response.raise_for_status()
        data = response.json()

        if "_source" in data:
            source = data["_source"]
        else:
            source = data

        row = {
            "complaint_id": source.get("complaint_id"),
            "date_received": source.get("date_received"),
            "product": source.get("product"),
            "sub_product": source.get("sub_product"),
            "issue": source.get("issue"),
            "sub_issue": source.get("sub_issue"),
            "company": source.get("company"),
            "state": source.get("state"),
            "zip_code": source.get("zip_code"),
            "company_response": source.get("company_response"),
            "timely_response": source.get("timely"),
            "submitted_via": source.get("submitted_via"),
        }

        df = pd.DataFrame([row])

        df["date_received"] = pd.to_datetime(
            df["date_received"],
            errors="coerce",
        )

        return df
