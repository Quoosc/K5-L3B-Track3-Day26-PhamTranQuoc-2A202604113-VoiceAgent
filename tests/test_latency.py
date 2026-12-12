from pipecat.frames.frames import (
    BotStartedSpeakingFrame,
    InterruptionFrame,
    UserStartedSpeakingFrame,
    UserStoppedSpeakingFrame,
)
from pipecat.observers.base_observer import FramePushed
from pipecat.processors.frame_processor import FrameDirection, FrameProcessor

from voice_agent.cli import main
from voice_agent.latency import TurnLatencyObserver
from voice_agent.transcript import TranscriptLogger, read_transcript


async def test_observer_records_only_first_answer_for_a_completed_turn(tmp_path):
    log = TranscriptLogger("test", tmp_path)
    observer = TurnLatencyObserver(log)
    processor = FrameProcessor()

    async def send(frame, timestamp, direction=FrameDirection.DOWNSTREAM):
        await observer.on_push_frame(
            FramePushed(processor, processor, frame, direction, timestamp)
        )

    await send(BotStartedSpeakingFrame(), 100_000_000)  # Lời chào.
    await send(UserStoppedSpeakingFrame(), 200_000_000)
    await send(UserStartedSpeakingFrame(), 250_000_000)  # Người dùng nói tiếp.
    await send(BotStartedSpeakingFrame(), 300_000_000)
    await send(UserStoppedSpeakingFrame(), 600_000_000)
    await send(InterruptionFrame(), 650_000_000)  # Hủy lượt đang chờ.
    await send(BotStartedSpeakingFrame(), 700_000_000)
    await send(UserStoppedSpeakingFrame(), 1_000_000_000)
    await send(BotStartedSpeakingFrame(), 1_400_000_000, FrameDirection.UPSTREAM)
    await send(BotStartedSpeakingFrame(), 1_500_000_000)
    await send(BotStartedSpeakingFrame(), 1_700_000_000)

    assert not observer.observe_every_push
    row, = read_transcript(log.path)
    assert row["event"] == "turn_latency"
    assert row["user_stopped_ns"] == 1_000_000_000
    assert row["bot_started_ns"] == 1_500_000_000
    assert row["latency_s"] == 0.5


def test_latency_command_supports_windows_globs_and_explicit_paths(tmp_path, capsys):
    first = TranscriptLogger("one", tmp_path)
    second = TranscriptLogger("two", tmp_path)
    first.write_turn_latency(0, 750_000_000)
    second.write_turn_latency(0, 250_000_000)
    second.write("assistant", "Một dòng transcript cũ.")

    assert main(["latency", str(tmp_path / "transcript-*.jsonl"), str(first.path)]) == 0
    assert "2 lượt | trung bình 0.500 s | p90 0.750 s" in capsys.readouterr().out


def test_latency_command_reports_missing_and_legacy_logs(tmp_path, capsys):
    assert main(["latency", str(tmp_path / "*.jsonl")]) == 1
    assert "Không tìm thấy transcript" in capsys.readouterr().out

    log = TranscriptLogger("legacy", tmp_path)
    log.write("assistant", "Lời chào.")
    assert main(["latency", str(log.path)]) == 1
    assert "Không có lượt nào" in capsys.readouterr().out
