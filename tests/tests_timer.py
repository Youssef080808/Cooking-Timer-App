# unit tests for the CookingTimer class and the time helper functions
# run from the top folder of the repo: python3 -m unittest discover -s tests -v

import unittest

from model.cooking_timer import (CookingTimer, TimerState, TimerError, MAX_SECONDS,
                                 step_size, time_from_parts, format_clock, format_friendly)


# tests for the timer itself, using a fake clock so no test has to actually wait
class TestCookingTimer(unittest.TestCase):

    # runs before every test: new timer with the fake clock at 0
    def setUp(self):
        self.now = 0

        # the timer calls this to know what time it is, so adding to self.now is like waiting
        self.timer = CookingTimer(clock=lambda: self.now)

    # new timer has no time set
    def test_new_timer_is_idle(self):
        self.assertEqual(self.timer.state, TimerState.IDLE)
        self.assertEqual(self.timer.remaining(), 0)

    # setting a time makes the timer ready to start
    def test_set_time_makes_it_ready(self):
        self.timer.set_time(300) # 5 min
        self.assertEqual(self.timer.state, TimerState.READY)
        self.assertEqual(self.timer.remaining(), 300)

    # time left goes down as the clock moves
    def test_counts_down(self):
        self.timer.set_time(300)
        self.timer.start()
        self.now += 100 # wait 100 seconds
        self.assertEqual(self.timer.remaining(), 200)

    # stop pauses the timer and the time left doesn't move until start is pressed again
    def test_pause_keeps_time_left(self):
        self.timer.set_time(300)
        self.timer.start()
        self.now += 100

        # pause with 200 seconds left
        self.timer.stop()
        self.assertEqual(self.timer.state, TimerState.PAUSED)

        # wait while paused, still 200 left
        self.now += 500
        self.assertEqual(self.timer.remaining(), 200)

        # resume and wait 50 more seconds
        self.timer.start()
        self.now += 50
        self.assertEqual(self.timer.remaining(), 150)

    # tick() returns True only once when the time is up, so the time's up effect only plays once
    def test_finishes_only_once(self):
        self.timer.set_time(10)
        self.timer.start()
        self.now += 10

        self.assertTrue(self.timer.tick())
        self.assertEqual(self.timer.state, TimerState.FINISHED)

        # second tick after it already finished
        self.assertFalse(self.timer.tick())

    # can't start with no time set
    def test_start_without_time_raises(self):
        with self.assertRaises(TimerError):
            self.timer.start()

    # can't change the time while it's running, needs stop first
    def test_set_time_while_running_raises(self):
        self.timer.set_time(300)
        self.timer.start()
        with self.assertRaises(TimerError):
            self.timer.set_time(60)

    # 24 h is the most the timer can be set to, and the time can't be negative
    def test_time_limits(self):
        self.timer.set_time(MAX_SECONDS)
        self.assertEqual(self.timer.remaining(), MAX_SECONDS)

        with self.assertRaises(TimerError):
            self.timer.set_time(MAX_SECONDS + 1)
        with self.assertRaises(TimerError):
            self.timer.set_time(-1)

    # the - button can't take the time below 0
    def test_add_time_below_zero_raises(self):
        self.timer.set_time(60)
        with self.assertRaises(TimerError):
            self.timer.add_time(-90) # 60 - 90 = -30

    # the + button can't take the time over 24 h
    def test_add_time_above_max_raises(self):
        self.timer.set_time(MAX_SECONDS - 10)
        with self.assertRaises(TimerError):
            self.timer.add_time(60)

    # the + button still works while the timer is running
    def test_add_time_while_running(self):
        self.timer.set_time(60)
        self.timer.start()
        self.timer.add_time(30)
        self.assertEqual(self.timer.remaining(), 90)


# tests for the helper functions in cooking_timer.py (no timer needed)
class TestTimerHelpers(unittest.TestCase):

    # how much one press of - or + changes the time, checked right at the edge of each range
    def test_step_size_boundaries(self):
        self.assertEqual(step_size(3600), 1800) # exactly 1 h gives 30 min so - doesn't jump to 0
        self.assertEqual(step_size(3601), 3600) # over 1 h gives 1 h
        self.assertEqual(step_size(900), 300) # 15 min gives 5 min
        self.assertEqual(step_size(899), 60) # just under 15 min gives 1 min
        self.assertEqual(step_size(300), 60) # 5 min gives 1 min
        self.assertEqual(step_size(299), 30) # just under 5 min gives 30 s
        self.assertEqual(step_size(60), 30) # 1 min gives 30 s
        self.assertEqual(step_size(59), 10) # under 1 min gives 10 s

    # turns the h / min / s boxes into seconds, empty boxes count as 0
    def test_time_from_parts(self):
        self.assertEqual(time_from_parts("1", "30", "0"), 5400) # 1 h 30 min
        self.assertEqual(time_from_parts("", "", ""), 0)
        self.assertEqual(time_from_parts("24", "0", "0"), 86400) # exactly 24 h is allowed

    # wrong values in the boxes raise TimerError
    def test_time_from_parts_bad_input(self):
        bad_inputs = [
            ("", "60", ""), # minutes only go up to 59
            ("abc", "", ""), # not a number
            ("-1", "", ""), # negative
            ("24", "0", "1"), # 1 second over 24 h
        ]
        for parts in bad_inputs:
            # subTest says which one failed instead of stopping at the first one
            with self.subTest(parts=parts):
                with self.assertRaises(TimerError):
                    time_from_parts(*parts) # * unpacks the tuple into the 3 arguments

    # times shown on the readout (HH:MM:SS) and in the recipe list (in words)
    def test_formatting(self):
        self.assertEqual(format_clock(390), "00:06:30")
        self.assertEqual(format_clock(0.2), "00:00:01") # rounds up so 00:00:00 only shows when time is up
        self.assertEqual(format_friendly(3900), "1 h 5 min")
        self.assertEqual(format_friendly(30), "30 s")


# runs only this file's tests: python3 -m tests.tests_timer (from the top folder)
if __name__ == "__main__":
    unittest.main()