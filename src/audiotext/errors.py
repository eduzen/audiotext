"""Safe, stage-specific errors for media processing."""

from __future__ import annotations

from enum import StrEnum


class ProcessingStage(StrEnum):
    """The stage at which processing failed."""

    PREPARATION = "preparation"
    DOWNLOAD = "download"
    TRANSCRIPTION = "transcription"
    STORAGE = "storage"
    RESPONSE = "response"
    INTERNAL = "internal"


_SAFE_MESSAGES: dict[ProcessingStage, str] = {
    ProcessingStage.PREPARATION: (
        "I couldn’t prepare that file for transcription. Please try sending it again."
    ),
    ProcessingStage.DOWNLOAD: (
        "I couldn’t download that file from Telegram. Please try sending it again."
    ),
    ProcessingStage.TRANSCRIPTION: (
        "I couldn’t decode or transcribe that media. Please check that it is a valid audio "
        "or video file and try again."
    ),
    ProcessingStage.STORAGE: (
        "I transcribed the file, but couldn’t save the transcript. Please try again later."
    ),
    ProcessingStage.RESPONSE: (
        "I transcribed the file, but couldn’t send the result. Please try again later."
    ),
    ProcessingStage.INTERNAL: "I couldn’t process that file. Please try again later.",
}


class ProcessingError(Exception):
    """An expected processing failure with a safe user-facing message."""

    def __init__(self, stage: ProcessingStage) -> None:
        self.stage = stage
        super().__init__(stage.value)

    @property
    def user_message(self) -> str:
        """Return the fixed message safe to send to a user."""
        return _SAFE_MESSAGES[self.stage]

