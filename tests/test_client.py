import json
from pathlib import Path
from unittest.mock import Mock, patch

import pandas as pd
import requests

from cfpb_client import CFPBClient


FIXTURES = Path(__file__).parent / "fixtures"


def load_fixture(filename):
    with open(
        FIXTURES / filename,
        encoding="utf-8",
    ) as f:
        return json.load(f)


def test_search_complaints_returns_dataframe():
    saved_response = load_fixture(
        "search_response.json"
    )

    mock_response = Mock()
    mock_response.status_code = 200
    mock_response.json.return_value = saved_response
    mock_response.raise_for_status.return_value = None

    with patch(
        "cfpb_client.client.requests.get",
        return_value=mock_response,
    ):
        client = CFPBClient(page_size=2)

        df = client.search_complaints(
            state="NY"
        )

    assert isinstance(df, pd.DataFrame)
    assert len(df) == 2
    assert "complaint_id" in df.columns
    assert "company" in df.columns
    assert "product" in df.columns


def test_get_complaint_returns_one_row():
    saved_response = load_fixture(
        "complaint_response.json"
    )

    mock_response = Mock()
    mock_response.status_code = 200
    mock_response.json.return_value = saved_response
    mock_response.raise_for_status.return_value = None

    with patch(
        "cfpb_client.client.requests.get",
        return_value=mock_response,
    ):
        client = CFPBClient()

        df = client.get_complaint(9999984)

    assert isinstance(df, pd.DataFrame)
    assert len(df) == 1
    assert "complaint_id" in df.columns


def test_request_retries_on_429():
    mock_response_429 = Mock()
    mock_response_429.status_code = 429
    mock_response_429.raise_for_status.side_effect = (
        requests.HTTPError("429 Too Many Requests")
    )

    mock_response_ok = Mock()
    mock_response_ok.status_code = 200
    mock_response_ok.raise_for_status.return_value = None
    mock_response_ok.json.return_value = {
        "hits": {
            "hits": []
        }
    }

    with patch(
        "cfpb_client.client.requests.get",
        side_effect=[
            mock_response_429,
            mock_response_ok,
        ],
    ):
        client = CFPBClient(
            page_size=2,
            max_retries=2,
        )

        result = client._request(
            params={"state": "NY"}
        )

    assert result == {
        "hits": {
            "hits": []
        }
    }


def test_timeout_is_raised_after_retries():
    with patch(
        "cfpb_client.client.requests.get",
        side_effect=requests.Timeout(
            "Request timed out"
        ),
    ):
        client = CFPBClient(
            max_retries=2
        )

        try:
            client._request(
                params={"state": "NY"}
            )

        except requests.Timeout:
            assert True

        else:
            assert False


def test_search_all_complaints_paginates():
    first_page = {
        "hits": {
            "hits": [
                {
                    "_source": {
                        "complaint_id": "1",
                        "company": "Company A",
                    }
                },
                {
                    "_source": {
                        "complaint_id": "2",
                        "company": "Company B",
                    }
                },
            ]
        }
    }

    second_page = {
        "hits": {
            "hits": [
                {
                    "_source": {
                        "complaint_id": "3",
                        "company": "Company C",
                    }
                }
            ]
        }
    }

    with patch.object(
        CFPBClient,
        "_request",
        side_effect=[
            first_page,
            second_page,
        ],
    ):
        client = CFPBClient(page_size=2)

        df = client.search_all_complaints(
            max_results=3,
            state="NY",
        )

    assert len(df) == 3
    assert list(df["complaint_id"]) == [
        "1",
        "2",
        "3",
    ]
