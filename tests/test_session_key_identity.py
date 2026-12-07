"""#3: a SessionKey can't be built with peer or thread but no channel, because
its string form would drop them and distinct keys would share one identity.
The string format of every valid key is unchanged."""
import pytest

from nodus_state import SessionKey


@pytest.mark.parametrize("kwargs, scoped", [
    ({"peer": "U1"}, "peer"),
    ({"thread": "T1"}, "thread"),
])
def test_peer_or_thread_without_channel_is_refused(kwargs, scoped):
    # Through 0.1.0: accepted, and serialised to "a!main" like SessionKey("a").
    with pytest.raises(ValueError, match=f"{scoped!r} needs a 'channel'"):
        SessionKey("a", **kwargs)


def test_distinct_valid_keys_have_distinct_strings():
    keys = [
        SessionKey("a"),
        SessionKey("a", channel="slack"),
        SessionKey("a", channel="slack", peer="U1"),
        SessionKey("a", channel="slack", peer="U2"),
        SessionKey("a", channel="slack", thread="T1"),
    ]
    strings = [k.to_string() for k in keys]
    assert len(set(strings)) == len(keys)


def test_the_string_format_is_unchanged():
    assert SessionKey("a").to_string() == "a!main"
    assert SessionKey("a", channel="slack").to_string() == "a!channel:slack"
    assert SessionKey("a", channel="slack", peer="U1").to_string() == "a!channel:slack!peer:U1"
    assert SessionKey("a", channel="slack", thread="T1").to_string() == "a!channel:slack!thread:T1"


@pytest.mark.parametrize("raw", ["a!main", "a!channel:slack", "a!channel:slack!peer:U1",
                                 "a!channel:slack!thread:T1"])
def test_every_valid_string_still_round_trips(raw):
    assert SessionKey.from_string(raw).to_string() == raw
