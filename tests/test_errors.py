import unittest

from audiotext.errors import ProcessingError, ProcessingStage


class ProcessingErrorTest(unittest.TestCase):
    def test_each_stage_has_a_safe_human_readable_message(self) -> None:
        for stage in ProcessingStage:
            with self.subTest(stage=stage):
                error = ProcessingError(stage)
                self.assertEqual(error.stage, stage)
                self.assertTrue(error.user_message)
                self.assertNotIn("{", error.user_message)
                self.assertNotIn("}", error.user_message)

    def test_exception_text_contains_only_the_stage(self) -> None:
        error = ProcessingError(ProcessingStage.DOWNLOAD)

        self.assertEqual(str(error), "download")
        self.assertNotIn("/", str(error))

