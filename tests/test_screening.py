import json
from unittest.mock import Mock, patch

from sourceragent.models import Candidate
from sourceragent.screening import screen_candidates


def _mock_text_block(text: str):
    block = Mock()
    block.type = "text"
    block.text = text
    return block


@patch("sourceragent.screening.Anthropic")
def test_screen_candidates_applies_scores_and_sorts(mock_anthropic_cls):
    mock_client = Mock()
    mock_anthropic_cls.return_value = mock_client

    payload = {
        "rankings": [
            {
                "url": "https://www.linkedin.com/in/a/",
                "score": 40,
                "strengths": ["Python"],
                "concerns": ["Sem experiência em AWS visível"],
                "rationale": "Aderência parcial.",
            },
            {
                "url": "https://www.linkedin.com/in/b/",
                "score": 90,
                "strengths": ["Python", "AWS", "Liderança técnica"],
                "concerns": [],
                "rationale": "Forte aderência à vaga.",
            },
        ]
    }
    mock_client.messages.create.return_value = Mock(
        content=[_mock_text_block(json.dumps(payload))]
    )

    candidates = [
        Candidate(
            url="https://www.linkedin.com/in/a/",
            raw_title="A",
            snippet="...",
            name="A",
        ),
        Candidate(
            url="https://www.linkedin.com/in/b/",
            raw_title="B",
            snippet="...",
            name="B",
        ),
    ]

    result = screen_candidates(candidates, job_description="Vaga de teste", model="claude-opus-5")

    assert [c.url for c in result] == [
        "https://www.linkedin.com/in/b/",
        "https://www.linkedin.com/in/a/",
    ]
    assert result[0].score == 90
    assert result[0].rationale == "Forte aderência à vaga."
    assert result[1].score == 40

    _, kwargs = mock_client.messages.create.call_args
    assert kwargs["model"] == "claude-opus-5"
    assert kwargs["output_config"]["format"]["type"] == "json_schema"


@patch("sourceragent.screening.Anthropic")
def test_screen_candidates_with_empty_list_skips_api_call(mock_anthropic_cls):
    result = screen_candidates([], job_description="Vaga de teste")
    assert result == []
    mock_anthropic_cls.assert_not_called()
