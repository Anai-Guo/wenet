import io
import tarfile

from wenet.dataset.datapipes import TarsDataPipe


def _make_tar(entries):
    buf = io.BytesIO()
    with tarfile.open(fileobj=buf, mode="w") as tar:
        for name, data in entries:
            info = tarfile.TarInfo(name)
            info.size = len(data)
            tar.addfile(info, io.BytesIO(data))
    buf.seek(0)
    return buf


def _keys(entries):
    source = [{
        "file_name": "data.list",
        "line": "shard.tar",
        "stream": _make_tar(entries),
    }]
    return [(e["key"], "txt" in e) for e in TarsDataPipe(source)]


GOOD = [("utt_good.txt", b"hello"), ("utt_good.wav", b"RIFF")]
# the transcript is not valid utf8, so the example can not be parsed
BAD = [("utt_bad.txt", b"\xff\xfe"), ("utt_bad.wav", b"RIFF")]


def test_unparsable_example_is_dropped_when_not_last():
    assert _keys(BAD + GOOD) == [("utt_good", True)]


def test_unparsable_example_is_dropped_when_last():
    assert _keys(GOOD + BAD) == [("utt_good", True)]


def test_only_example_unparsable_yields_nothing():
    assert _keys(BAD) == []
