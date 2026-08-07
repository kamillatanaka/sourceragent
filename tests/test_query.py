from sourceragent.query import build_xray_query


def test_base_query_always_scopes_to_linkedin_profiles():
    query = build_xray_query()
    assert query == "site:linkedin.com/in"


def test_title_variations_are_ored_together():
    query = build_xray_query(title=["Backend Engineer", "Engenheiro Backend"])
    assert '("Backend Engineer" OR "Engenheiro Backend")' in query


def test_skills_are_anded_as_separate_quoted_terms():
    query = build_xray_query(skills=["Python", "AWS"])
    assert '"Python"' in query
    assert '"AWS"' in query


def test_location_is_quoted():
    query = build_xray_query(location="São Paulo")
    assert '"São Paulo"' in query


def test_exclude_terms_are_negated():
    query = build_xray_query(exclude=["Estágio", "Júnior"])
    assert '-"Estágio"' in query
    assert '-"Júnior"' in query


def test_raw_query_overrides_everything_else():
    query = build_xray_query(
        title=["ignored"],
        skills=["ignored"],
        raw_query='site:linkedin.com/in "custom query"',
    )
    assert query == 'site:linkedin.com/in "custom query"'


def test_full_query_combines_all_filters():
    query = build_xray_query(
        title=["Backend Engineer"],
        skills=["Python", "AWS"],
        location="São Paulo",
        keywords=["fintech"],
        exclude=["estágio"],
    )
    assert query.startswith("site:linkedin.com/in")
    assert '("Backend Engineer")' in query
    assert '"Python"' in query
    assert '"AWS"' in query
    assert '"São Paulo"' in query
    assert '"fintech"' in query
    assert '-"estágio"' in query
