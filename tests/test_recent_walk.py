import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "backend"))

import play_history  # noqa: E402
from player import QueuePlayer  # noqa: E402


def row(vid):
    return {"videoId": vid}


def ids(rows):
    return [r["videoId"] for r in rows]


HISTORY = [row("a"), row("b"), row("c")]  # newest first


class WalkTest(unittest.TestCase):
    def test_previous_goes_to_an_older_track(self):
        _, item = play_history.walk(None, HISTORY, "a", +1)
        self.assertEqual(item["videoId"], "b")

    def test_next_goes_to_a_newer_track(self):
        _, item = play_history.walk(None, HISTORY, "b", -1)
        self.assertEqual(item["videoId"], "a")

    def test_runs_off_both_ends(self):
        self.assertIsNone(play_history.walk(None, HISTORY, "c", +1)[1])
        self.assertIsNone(play_history.walk(None, HISTORY, "a", -1)[1])

    def test_track_missing_from_history_counts_as_newest(self):
        rows, item = play_history.walk(None, HISTORY, "z", +1)
        self.assertEqual(item["videoId"], "a")
        self.assertEqual(ids(rows), ["z", "a", "b", "c"])

    def test_nothing_playing_previous_takes_the_newest(self):
        _, item = play_history.walk(None, HISTORY, "", +1)
        self.assertEqual(item["videoId"], "a")

    def test_frozen_trail_does_not_ping_pong(self):
        # Playing b moves it to the top of the live history. Walking the frozen
        # trail still reaches c, not a again.
        trail, item = play_history.walk(None, HISTORY, "a", +1)
        self.assertEqual(item["videoId"], "b")
        reordered = [row("b"), row("a"), row("c")]
        trail, item = play_history.walk(trail, reordered, "b", +1)
        self.assertEqual(item["videoId"], "c")


class PlayerWalkTest(unittest.TestCase):
    """next / previous on the real QueuePlayer, with playback itself stubbed."""

    def make(self, queue, index=0, history=None):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        player = QueuePlayer(Path(tmp.name), history=lambda: history if history is not None else HISTORY)
        player.queue = [row(v) for v in queue]
        player.index = index
        played = []
        player._play_current = lambda start=True: played.append(player.current["videoId"])
        player._stop_deck = lambda: played.append("STOP")
        return player, played

    def test_previous_walks_recent_when_nothing_is_queued(self):
        player, played = self.make(["a"])
        player.previous()
        player.previous()
        self.assertEqual(played, ["b", "c"])

    def test_next_walks_back_up_after_previous(self):
        player, played = self.make(["a"])
        player.previous()
        player.previous()
        player.next()
        self.assertEqual(played, ["b", "c", "b"])

    def test_next_at_the_newest_track_stops(self):
        player, played = self.make(["a"])
        player.next()
        self.assertEqual(played, ["STOP"])
        self.assertFalse(player.playing)

    def test_previous_at_the_oldest_track_restarts_it(self):
        player, played = self.make(["c"])
        player.seek = lambda ms: played.append(("seek", ms))
        player.previous()
        self.assertEqual(played, [("seek", 0)])

    def test_a_real_queue_is_left_alone(self):
        player, played = self.make(["x", "y"], index=0)
        player.seek = lambda ms: played.append(("seek", ms))
        player.previous()
        self.assertEqual(played, [("seek", 0)])

    def test_sleep_timer_still_stops_instead_of_walking(self):
        player, played = self.make(["b"])
        player._sleep_after = "track"
        player.next()
        self.assertEqual(played, ["STOP"])

    def test_playing_something_new_starts_a_fresh_walk(self):
        player, played = self.make(["a"])
        player.previous()
        player.queue = [row("c")]
        player.index = 0
        player.next()
        self.assertEqual(played, ["b", "b"])


if __name__ == "__main__":
    unittest.main()
