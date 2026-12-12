"""Đo thời gian từ lúc Pipecat chốt lượt đến lúc transport bắt đầu phát audio."""

from pipecat.frames.frames import (
    BotStartedSpeakingFrame,
    InterruptionFrame,
    UserStartedSpeakingFrame,
    UserStoppedSpeakingFrame,
)
from pipecat.observers.base_observer import BaseObserver, FramePushed
from pipecat.processors.frame_processor import FrameDirection

from .transcript import TranscriptLogger


class TurnLatencyObserver(BaseObserver):
    def __init__(self, transcript: TranscriptLogger):
        super().__init__(observe_every_push=False)
        self._transcript = transcript
        self._user_stopped_ns: int | None = None

    async def on_push_frame(self, data: FramePushed):
        if data.direction != FrameDirection.DOWNSTREAM:
            return

        if isinstance(data.frame, (UserStartedSpeakingFrame, InterruptionFrame)):
            self._user_stopped_ns = None
        elif isinstance(data.frame, UserStoppedSpeakingFrame):
            self._user_stopped_ns = data.timestamp
        elif isinstance(data.frame, BotStartedSpeakingFrame) and self._user_stopped_ns is not None:
            stopped_ns = self._user_stopped_ns
            self._user_stopped_ns = None
            if data.timestamp >= stopped_ns:
                self._transcript.write_turn_latency(stopped_ns, data.timestamp)
