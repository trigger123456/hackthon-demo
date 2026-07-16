import math
import struct
import tempfile
import unittest
import wave
from pathlib import Path
from unittest.mock import patch

from app.core.storage import detect_input_type
from app.services.audio_agent import (
    _TranscriptionResult,
    _load_dashscope_api_key_from_csv,
    _profile_wav,
    _transcribe_with_dashscope_asr,
    _transcribe_with_dashscope_native_asr,
    analyze_audio,
)


class AudioAgentTest(unittest.TestCase):
    def test_video_audio_reports_missing_ffmpeg(self):
        with patch("app.services.audio_agent.find_ffmpeg", return_value=None):
            result = analyze_audio("task_audio_test", Path("demo.mp4"), "video")

        self.assertEqual(result.metadata["mode"], "tool_missing")
        self.assertIn("ffmpeg", result.summary)
        self.assertGreater(len(result.evidence), 0)

    def test_audio_file_reports_missing_ffmpeg(self):
        with patch("app.services.audio_agent.find_ffmpeg", return_value=None):
            result = analyze_audio("task_audio_test", Path("speech.mp3"), "audio")

        self.assertEqual(result.metadata["mode"], "tool_missing")
        self.assertIn("ffmpeg", result.summary)

    def test_detects_supported_audio_extensions(self):
        self.assertEqual(detect_input_type(Path("speech.mp3")), "audio")
        self.assertEqual(detect_input_type(Path("speech.m4a")), "audio")
        self.assertEqual(detect_input_type(Path("speech.wav")), "audio")

    def test_profile_wav_detects_active_audio(self):
        with tempfile.TemporaryDirectory() as tmp:
            wav_path = Path(tmp) / "tone.wav"
            _write_test_tone(wav_path)

            profile = _profile_wav(wav_path)

        self.assertGreater(profile["duration_seconds"], 0.9)
        self.assertGreater(profile["rms_percent"], 10.0)
        self.assertGreater(profile["speech_like_ratio"], 0.5)

    def test_dashscope_asr_skips_without_api_key(self):
        with tempfile.TemporaryDirectory() as tmp:
            wav_path = Path(tmp) / "tone.wav"
            _write_test_tone(wav_path)

            with patch.dict("os.environ", {"SCENEMIND_ASR_API_KEY": "", "DASHSCOPE_API_KEY": ""}, clear=False):
                result = _transcribe_with_dashscope_asr(wav_path, api_key="", model="qwen3-asr-flash")

        self.assertEqual(result.mode, "asr_not_configured")
        self.assertEqual(result.text, "")

    def test_loads_dashscope_key_from_exported_csv(self):
        with tempfile.TemporaryDirectory() as tmp:
            csv_path = Path(tmp) / "api-key.csv"
            csv_path.write_text(
                "id,6163382\n"
                "apiKey,sk-test-secret\n"
                "apiHost,example.aliyuncs.com\n",
                encoding="utf-8",
            )
            with patch.dict("os.environ", {"SCENEMIND_DASHSCOPE_KEY_CSV": str(csv_path)}, clear=False):
                key = _load_dashscope_api_key_from_csv()

        self.assertEqual(key, "sk-test-secret")

    def test_audio_agent_uses_asr_config(self):
        with patch("app.services.audio_agent._extract_audio_with_ffmpeg") as extract_audio:
            extract_audio.return_value.ok = True
            extract_audio.return_value.mode = "extracted"
            with patch("app.services.audio_agent._profile_wav") as profile_wav:
                profile_wav.return_value = {
                    "duration_seconds": 3.0,
                    "rms_percent": 8.0,
                    "peak_percent": 24.0,
                    "speech_like_ratio": 0.4,
                    "sample_rate": 16000,
                }
                with patch("app.services.audio_agent._transcribe_with_dashscope_asr") as transcribe:
                    transcribe.return_value = _TranscriptionResult(
                        text="同学们看这里",
                        mode="dashscope_asr",
                        model="qwen3-asr-flash",
                    )

                    result = analyze_audio(
                        "task_audio_test",
                        Path("speech.mp3"),
                        "audio",
                        asr_api_key="test-key",
                        asr_model="qwen3-asr-flash",
                        asr_api_base="https://dashscope.aliyuncs.com/compatible-mode/v1",
                    )

        self.assertEqual(result.transcript, "同学们看这里")
        self.assertEqual(result.metadata["asr_mode"], "dashscope_asr")
        self.assertEqual(result.metadata["asr_model"], "qwen3-asr-flash")

    def test_native_asr_requires_public_file_url(self):
        result = _transcribe_with_dashscope_native_asr(
            api_key="test-key",
            model="fun-asr-mtl",
            file_url="",
        )

        self.assertEqual(result.mode, "dashscope_native_asr_required")
        self.assertIn("公网", result.error)

    def test_native_asr_extracts_polled_transcript(self):
        with patch("app.services.audio_agent._dashscope_native_submit") as submit:
            submit.return_value = {"output": {"task_id": "task-123", "task_status": "PENDING"}}
            with patch("app.services.audio_agent._poll_dashscope_task") as poll:
                poll.return_value = {"output": {"task_status": "SUCCEEDED", "transcript": "这里是云端转写结果"}}

                result = _transcribe_with_dashscope_native_asr(
                    api_key="test-key",
                    model="fun-asr-mtl",
                    file_url="https://example.com/audio.m4a",
                )

        self.assertEqual(result.mode, "dashscope_native_asr")
        self.assertEqual(result.text, "这里是云端转写结果")


def _write_test_tone(path: Path) -> None:
    sample_rate = 16000
    duration_seconds = 1.0
    samples = []
    for index in range(int(sample_rate * duration_seconds)):
        value = int(math.sin(2 * math.pi * 440 * index / sample_rate) * 12000)
        samples.append(struct.pack("<h", value))

    with wave.open(str(path), "wb") as writer:
        writer.setnchannels(1)
        writer.setsampwidth(2)
        writer.setframerate(sample_rate)
        writer.writeframes(b"".join(samples))


if __name__ == "__main__":
    unittest.main()
