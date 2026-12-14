"""Production stop policy: no new identity acceptance rules."""
import time

class RecognitionTimeout(RuntimeError):
    pass


def check_deadline(deadline):
    if deadline is not None and time.monotonic() >= deadline:
        raise RecognitionTimeout('识别超时：已取消皮肤更改')
