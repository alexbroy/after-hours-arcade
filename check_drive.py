"""Replay four controlled drives on the team's candidate; print a hash for QA."""
import hashlib
import io
import random
import runpy
import sys
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch

source = Path(sys.argv[1])
print("SHA256", hashlib.sha256(source.read_bytes()).hexdigest())

def drive(keys, gains, flips, expected):
    draws = iter(gains)
    def randint(low, high):
        lo, hi, value = next(draws)
        assert (lo, hi) == (low, high) and lo <= value <= hi
        return value
    buffer = io.StringIO()
    with patch("builtins.input", side_effect=keys) as inputs, \
         patch.object(random.Random, "randint", side_effect=randint), \
         patch.object(random.Random, "random", side_effect=flips) as coin, \
         redirect_stdout(buffer):
        runpy.run_path(str(source), run_name="__main__")
    transcript = buffer.getvalue().lower()
    assert all(fragment in transcript for fragment in expected), transcript
    assert inputs.call_count == len(keys) and coin.call_count == len(flips)
    assert next(draws, None) is None
    return transcript

run = lambda value: (1, 4, value)
passed = lambda value: (3, 8, value)
first = drive(["x","R","R","R","R","N"], list(map(run,[1,2,3,4])), [],
              ["1st down, 10 yards", "please enter", "4th down, 4 yards", "touchdown"])
assert "you lose" not in first
drive(["P","P","N"], [passed(3),passed(8)], [.5,.99], ["2nd down, 7 yards", "touchdown"])
replay = drive(["P"]*4 + ["Y","R","R","R","N"], list(map(run,[4,4,4])), [0,.49,.1,.2],
               ["4th down, 10 yards", "you lose", "touchdown"])
assert replay.count("1st down, 10 yards")==2 and replay.count("incomplete pass")==4
print("PASS opening, gain bounds/endpoints, pass threshold, invalid input, exact fourth-down win, overshoot, fourth-down loss, replay.")
