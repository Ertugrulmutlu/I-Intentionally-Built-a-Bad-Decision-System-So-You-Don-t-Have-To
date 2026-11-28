import contextlib
import io
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import bad_system
import global_state
import good_system


class GoodPipelineTests(unittest.TestCase):
    def setUp(self):
        self.config = good_system.PipelineConfig(simulate_latency_sec=0)

    def test_same_input_returns_same_result(self):
        text = "Trend XYZ is going viral on TikTok."
        results = [good_system.run_pipeline(text, self.config) for _ in range(5)]
        self.assertTrue(all(result == results[0] for result in results))

    def test_other_requests_do_not_change_result(self):
        text = "A new sneaker trend is emerging."
        expected = good_system.run_pipeline(text, self.config)
        good_system.run_pipeline("Unrelated input with different length.", self.config)
        self.assertEqual(expected, good_system.run_pipeline(text, self.config))

    def test_empty_input(self):
        result = good_system.run_pipeline("", self.config)
        self.assertEqual(result.keywords, ["empty"])
        self.assertEqual(result.meta["token_count"], 0)
        self.assertEqual(result.meta["text_len"], 0)

    def test_no_pipeline_file_writes(self):
        previous = Path.cwd()
        with tempfile.TemporaryDirectory() as directory:
            try:
                os.chdir(directory)
                good_system.run_pipeline("Example input", self.config)
                self.assertEqual(list(Path(directory).iterdir()), [])
            finally:
                os.chdir(previous)


class BadPipelineDemonstrationTests(unittest.TestCase):
    def test_accumulation_and_hidden_io_are_intentional(self):
        previous = Path.cwd()
        text = "Synthetic example text"
        with tempfile.TemporaryDirectory() as directory:
            try:
                os.chdir(directory)
                with (
                    patch.multiple(global_state, CURRENT_SCORE=0, LAST_TEXT=None,
                                   LAST_KEYWORDS=[], LAST_ACTION=None, RUN_COUNT=0),
                    patch.object(bad_system.random, "randint", return_value=0),
                    patch.object(bad_system.time, "sleep", return_value=None),
                    contextlib.redirect_stdout(io.StringIO()),
                ):
                    first = bad_system.pipeline(text)
                    second = bad_system.pipeline(text)
                    self.assertGreater(second["score"], first["score"])
                    self.assertEqual(global_state.RUN_COUNT, 2)
                    self.assertEqual(Path("tmp/log.txt").read_text(encoding="utf-8").splitlines(), [text, text])
                    self.assertEqual(Path("tmp/action.txt").read_text(encoding="utf-8"), second["action"])
            finally:
                os.chdir(previous)


if __name__ == "__main__":
    unittest.main()
