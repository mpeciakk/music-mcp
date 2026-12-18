import numpy as np

from music_mcp import analysis

SECOND = analysis.CLAP_SAMPLE_RATE


def spans(samples: int) -> list[tuple[int, int]]:
    audio = np.arange(samples)
    return [(int(window[0]), int(window[-1]) + 1) for window in analysis.windows(audio)]


def test_preview_a_few_milliseconds_over_30_s_still_gets_three_windows():
    assert len(spans(1_440_705)) == 3


def test_preview_just_under_30_s_gets_three_windows_reaching_both_ends():
    samples = 30 * SECOND - 480

    windows = spans(samples)

    assert len(windows) == 3
    assert windows[0][0] == 0
    assert windows[-1][1] == samples
    assert all(end - start == 10 * SECOND for start, end in windows)


def test_clip_shorter_than_one_window_is_used_whole():
    assert spans(5 * SECOND) == [(0, 5 * SECOND)]
