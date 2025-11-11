from api.index import extract_video_id


def test_extract_from_full_url():
    url = "https://www.youtube.com/watch?v=dQw4w9WgXcQ"
    assert extract_video_id(url) == "dQw4w9WgXcQ"


def test_extract_from_short_url():
    url = "https://youtu.be/dQw4w9WgXcQ"
    assert extract_video_id(url) == "dQw4w9WgXcQ"


def test_extract_from_id():
    assert extract_video_id("dQw4w9WgXcQ") == "dQw4w9WgXcQ"


def test_extract_from_path():
    url = "https://m.youtube.com/embed/dQw4w9WgXcQ"
    assert extract_video_id(url) == "dQw4w9WgXcQ"


def test_invalid_url():
    try:
        extract_video_id("")
    except ValueError as exc:
        assert "Missing" in str(exc)
    else:
        raise AssertionError("Expected ValueError")
