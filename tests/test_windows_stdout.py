from io import BytesIO, StringIO, TextIOWrapper
from types import SimpleNamespace

import pytest

from skydive_agent import _stdio


def test_redirected_gbk_keeps_chinese_and_escapes_unencodable_output(monkeypatch):
    raw = BytesIO()
    with TextIOWrapper(raw, encoding="gbk", errors="strict", write_through=True) as output:
        monkeypatch.setattr(_stdio, "sys", SimpleNamespace(platform="win32", stdout=output))
        line = "\u4e2d\u6587 \u2212 \u2663"
        with pytest.raises(UnicodeEncodeError):
            output.write(line)
        _stdio.configure_windows_stdout()
        output.write(line)
        assert output.encoding == "gbk"
        assert raw.getvalue().decode("gbk") == "\u4e2d\u6587 \\u2212 \\u2663"


def test_no_change_to_non_windows_or_host_managed_stream(monkeypatch):
    with TextIOWrapper(BytesIO(), encoding="ascii", errors="strict") as output:
        monkeypatch.setattr(_stdio, "sys", SimpleNamespace(platform="linux", stdout=output))
        _stdio.configure_windows_stdout()
        assert output.errors == "strict"
    for stream in (StringIO(), None):
        monkeypatch.setattr(_stdio, "sys", SimpleNamespace(platform="win32", stdout=stream))
        _stdio.configure_windows_stdout()
