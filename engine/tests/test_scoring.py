from phrase_test import same


def test_formatting_differences_still_count():
    assert same("Remind me to call mom at 5 p.m.", "remind me to call mom at 5pm")
    assert same("pay rent on January 5th.", "pay rent on January 5")
    assert same("Open the Spotify!", "open Spotify")


def test_missing_words_do_not_count():
    assert not same("to drink water", "remind me to drink water")
