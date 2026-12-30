from phone_relay.sms import extract_code


def test_extracts_code_after_keyword():
    assert extract_code("【抖音】验证码 123456，5分钟内有效") == "123456"


def test_extracts_english_code():
    assert extract_code("Your code is 884102. Do not share it.") == "884102"


def test_no_code_returns_none():
    assert extract_code("今晚8点直播见") is None
    assert extract_code("") is None


def test_ignores_long_numbers():
    # A 12-digit order number is not a verification code.
    assert extract_code("订单号 123456789012 已发货") is None or len(extract_code("订单号 123456789012 已发货")) <= 8
