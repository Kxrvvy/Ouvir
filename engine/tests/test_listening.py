from listening import RATE, should_stop


def seconds(n):
    return int(n * RATE)


def test_waits_for_speech_then_gives_up_after_six_seconds():
    assert not should_stop([], seconds(5.9))
    assert should_stop([], seconds(6))


def test_stops_after_silence_following_speech():
    speech = [{"start": seconds(1), "end": seconds(2)}]
    assert not should_stop(speech, seconds(2.7))
    assert should_stop(speech, seconds(2.8))


def test_never_runs_past_fifteen_seconds():
    speech = [{"start": 0, "end": seconds(15)}]
    assert should_stop(speech, seconds(15))
