from unittest.mock import Mock, patch

from sourceragent.search import _split_title, search_linkedin_profiles


def test_split_title_with_name_and_headline():
    name, headline = _split_title("Jane Doe - Senior Backend Engineer - Acme | LinkedIn")
    assert name == "Jane Doe"
    assert headline == "Senior Backend Engineer - Acme"


def test_split_title_with_only_name():
    name, headline = _split_title("Jane Doe | LinkedIn")
    assert name == "Jane Doe"
    assert headline == ""


def _mock_response(items):
    resp = Mock()
    resp.raise_for_status = Mock()
    resp.json.return_value = {"items": items}
    return resp


@patch("sourceragent.search.requests.get")
def test_search_filters_non_profile_links_and_parses_results(mock_get):
    mock_get.side_effect = [
        _mock_response(
            [
                {
                    "title": "Jane Doe - Backend Engineer - Acme | LinkedIn",
                    "link": "https://www.linkedin.com/in/janedoe/",
                    "snippet": "Backend engineer with 5 years of experience...",
                },
                {
                    "title": "LinkedIn company page",
                    "link": "https://www.linkedin.com/company/acme/",
                    "snippet": "Acme is a company.",
                },
            ]
        ),
        _mock_response([]),
    ]

    results = search_linkedin_profiles(
        query="site:linkedin.com/in test",
        api_key="fake-key",
        cse_id="fake-cse",
        max_results=10,
    )

    assert len(results) == 1
    assert results[0].url == "https://www.linkedin.com/in/janedoe/"
    assert results[0].name == "Jane Doe"
    assert results[0].headline == "Backend Engineer - Acme"


@patch("sourceragent.search.requests.get")
def test_search_stops_when_no_more_items(mock_get):
    mock_get.return_value = _mock_response([])

    results = search_linkedin_profiles(
        query="site:linkedin.com/in test",
        api_key="fake-key",
        cse_id="fake-cse",
        max_results=10,
    )

    assert results == []
    mock_get.assert_called_once()


@patch("sourceragent.search.requests.get")
def test_search_respects_max_results(mock_get):
    page_of_10 = [
        {
            "title": f"Candidate {i} - Engineer | LinkedIn",
            "link": f"https://www.linkedin.com/in/candidate{i}/",
            "snippet": "...",
        }
        for i in range(10)
    ]
    mock_get.return_value = _mock_response(page_of_10)

    results = search_linkedin_profiles(
        query="site:linkedin.com/in test",
        api_key="fake-key",
        cse_id="fake-cse",
        max_results=5,
    )

    assert len(results) == 5
