from krios.output_style import DEFAULT_OUTPUT_STYLE, find_us_spellings


def test_default_locale_is_uk_english() -> None:
    assert DEFAULT_OUTPUT_STYLE.locale == "en-GB"
    assert "UK (British) English" in DEFAULT_OUTPUT_STYLE.system_instruction()


def test_flags_american_spellings() -> None:
    hits = find_us_spellings("We analyze organizational Behavior at the center.")
    assert ("analyze", "analyse") in hits
    assert ("organizational", "organisational") in hits
    assert ("Behavior", "behaviour") in hits
    assert ("center", "centre") in hits


def test_uk_text_passes() -> None:
    assert find_us_spellings("We analyse organisational behaviour and judgement.") == []
