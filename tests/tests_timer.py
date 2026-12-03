# unit tests for the CookingTimer class and the timer helper functions

import unittest

from model.cooking_timer import CookingTimer, TimerState, TimerError, MAX_SECONDS
from model.cooking_timer import step_size, time_from_parts, format_clock, format_friendly


# tests for the timer (uses a fake clock so the tests don't have to actually wait)
class TestCookingTimer(unittest.TestCase):

    # helper function that runs before every test that makes a new timer with the fake clock at 0
    def setUp(self):
        self.now = 0
        self.timer = CookingTimer(clock=self.fake_clock)

    # the timer calls this to get the time, so adding to self.now is like waiting
    def fake_clock(self):
        return self.now

    # test for a new timer (nothing set yet)
    def test_new_timer(self):
        self.assertEqual(self.timer.state, TimerState.IDLE)
        self.assertEqual(self.timer.remaining(), 0)

    # test for setting a time (timer should be ready to start)
    def test_set_time(self):
        self.timer.set_time(300)
        self.assertEqual(self.timer.state, TimerState.READY)
        self.assertEqual(self.timer.remaining(), 300)

    # test for the countdown
    def test_counts_down(self):
        self.timer.set_time(300)
        self.timer.start()
        self.now = 100 # 100 seconds later
        self.assertEqual(self.timer.remaining(), 200)

    # test for pausing and resuming (time left shouldn't change while paused)
    def test_pause_and_resume(self):
        self.timer.set_time(300)
        self.timer.start()
        self.now = 100

        # pause with 200 seconds left
        self.timer.stop()
        self.assertEqual(self.timer.state, TimerState.PAUSED)

        # wait 500 seconds while paused, still 200 left
        self.now = 600
        self.assertEqual(self.timer.remaining(), 200)

        # resume and wait 50 more seconds
        self.timer.start()
        self.now = 650
        self.assertEqual(self.timer.remaining(), 150)

    # test for the timer finishing (tick should only return True once so the alarm only plays once)
    def test_finishes_once(self):
        self.timer.set_time(10)
        self.timer.start()
        self.now = 10

        self.assertTrue(self.timer.tick())
        self.assertEqual(self.timer.state, TimerState.FINISHED)
        self.assertFalse(self.timer.tick())

    # test for pressing start with no time set
    def test_start_without_time(self):
        with self.assertRaises(TimerError):
            self.timer.start()

    # test for changing the time while it's running (should stop first)
    def test_set_time_while_running(self):
        self.timer.set_time(300)
        self.timer.start()
        with self.assertRaises(TimerError):
            self.timer.set_time(60)

    # test for the time limits (from 0 up to 24 hours)
    def test_time_limits(self):
        self.timer.set_time(MAX_SECONDS) # (24 h = 86,400 s)
        self.assertEqual(self.timer.remaining(), MAX_SECONDS)

        with self.assertRaises(TimerError):
            self.timer.set_time(MAX_SECONDS + 1)
        with self.assertRaises(TimerError):
            self.timer.set_time(-1)

    # test for the - button going below 0
    def test_add_time_below_zero(self):
        self.timer.set_time(60)
        with self.assertRaises(TimerError):
            self.timer.add_time(-90) # 60 - 90 = -30

    # test for the + button going over 24 hours
    def test_add_time_over_max(self):
        self.timer.set_time(MAX_SECONDS - 10)
        with self.assertRaises(TimerError):
            self.timer.add_time(60) # 10 secs under 24 hours + 60 = 50 secs over

    # test for the + button while the timer is running
    def test_add_time_while_running(self):
        self.timer.set_time(60)
        self.timer.start()
        self.timer.add_time(30)
        self.assertEqual(self.timer.remaining(), 90)


# tests for the helper functions (no timer needed)
class TestTimerHelpers(unittest.TestCase):

    # test for how much the - and + buttons change the time (checked at the edge of each range)
    def test_step_size(self):
        self.assertEqual(step_size(3600), 1800) # exactly 1h should have 30 min, (1h=3600)
        self.assertEqual(step_size(3650), 3600) # over 1h should have 1h, ()
        self.assertEqual(step_size(900), 300) # 15 min should have 5 min, (15m=900, 5m=300)
        self.assertEqual(step_size(850), 60) # under 15 min should have 1 min
        self.assertEqual(step_size(300), 60) # 5 min should have 1 min
        self.assertEqual(step_size(250), 30) # under 5 min should have 30 secs
        self.assertEqual(step_size(60), 30) # 1 min should have 30 secs
        self.assertEqual(step_size(50), 10) # under 1 min should have 10 secs

    # test for turning the hours, minutes and seconds boxes into seconds (empty boxes count as 0)
    def test_time_from_parts(self):
        self.assertEqual(time_from_parts("1", "23", "0"), 4980) # 1 hour 23 min = 4980
        self.assertEqual(time_from_parts("", "", ""), 0)

        # check edge points
        self.assertEqual(time_from_parts("24", "0", "0"), 86400) # 24 hours is the maximum allowed
        self.assertEqual(time_from_parts("0", "0", "1"), 1) # 1 second is the least allowed

    # test for wrong values in the boxes
    def test_time_from_parts_bad_input(self):
        # minutes only go up to 59
        with self.assertRaises(TimerError):
            time_from_parts("", "60", "")

        # not a number
        with self.assertRaises(TimerError):
            time_from_parts("abc", "", "")

        # negative number
        with self.assertRaises(TimerError):
            time_from_parts("-1", "", "")

        # 1 second over 24 hours
        with self.assertRaises(TimerError):
            time_from_parts("24", "0", "1")

    # test for how the times are shown on the screen
    def test_formatting(self):
        self.assertEqual(format_clock(390), "00:06:30")
        self.assertEqual(format_clock(0.2), "00:00:01") # rounds up so 00:00:00 only shows when time is up
        self.assertEqual(format_friendly(3900), "1 h 5 min")
        self.assertEqual(format_friendly(30), "30 s")


# runs only this file's tests (python3 -m tests.tests_timer)
if __name__ == "__main__":
    unittest.main()