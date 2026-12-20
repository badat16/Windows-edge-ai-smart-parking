"""
Offline-ready Vietnamese Voice Notifier for Smart Parking System (Raspberry Pi 5).

Plays pre-generated natural Vietnamese neural TTS WAV clips asynchronously via PipeWire
(`pw-play`) with automatic fallback to `ffplay` / `aplay`.

To (re)generate all voice clips (requires internet once):
    .venv/bin/python -m core.voice_notifier --generate
"""

from __future__ import annotations

import asyncio
from pathlib import Path
import shutil
import subprocess
import sys
import threading
from typing import Dict, List, Optional, Sequence

if sys.platform == "win32":
    import winsound
else:
    winsound = None


# Default Vietnamese Neural Voice (Microsoft Edge TTS - female, natural Northern Vietnamese)
DEFAULT_TTS_VOICE = "vi-VN-HoaiMyNeural"
DEFAULT_TTS_RATE = "+5%"

# Pre-generated voice phrases (100% offline playback once generated into assets/audio/*.wav)
VOICE_PHRASES: Dict[str, str] = {
    # Success events
    "checkin_success": "Check-in thành công. Mời xe di chuyển vào bãi.",
    "checkout_success": "Check-out thành công. Cảm ơn và hẹn gặp lại quý khách.",
    "manual_exit_approved": "Đã duyệt mở cổng ra. Mời xe di chuyển ra khỏi bãi.",
    # Check-in errors
    "parking_full": "Bãi xe đã đầy. Vui lòng quay lại sau.",
    "no_face": "Không nhận diện được khuôn mặt. Vui lòng nhìn thẳng vào camera và thử lại.",
    "no_plate": "Không đọc được biển số xe. Vui lòng thử lại.",
    "duplicate_plate": "Biển số này hiện đang gửi trong bãi. Vui lòng kiểm tra lại.",
    # Check-out errors
    "plate_not_found": "Biển số không hợp lệ hoặc không có trong bãi. Vui lòng thử lại.",
    "face_mismatch": "Cảnh báo! Khuôn mặt không khớp với lúc vào bãi. Cổng đã khóa.",
    "checkout_failed": "Xác thực ra bãi không thành công. Vui lòng thử lại.",
    # Find My Car (chained with slot_<ID>)
    "find_car_found": "Đã tìm thấy xe của bạn, đang đỗ tại",
    "find_car_moving": "Đã tìm thấy xe của bạn. Xe hiện đang di chuyển trong bãi.",
    "find_car_not_found": "Không tìm thấy thông tin xe của bạn trong bãi.",
    # 12 Parking Slots (A1..D3)
    "slot_A1": "ô A 1, khu A.",
    "slot_A2": "ô A 2, khu A.",
    "slot_A3": "ô A 3, khu A.",
    "slot_B1": "ô B 1, khu B.",
    "slot_B2": "ô B 2, khu B.",
    "slot_B3": "ô B 3, khu B.",
    "slot_C1": "ô C 1, khu C.",
    "slot_C2": "ô C 2, khu C.",
    "slot_C3": "ô C 3, khu C.",
    "slot_D1": "ô D 1, khu D.",
    "slot_D2": "ô D 2, khu D.",
    "slot_D3": "ô D 3, khu D.",
}


class VoiceNotifier:
    """Non-blocking background voice announcer backed by pre-generated WAV clips."""

    def __init__(
        self,
        audio_dir: Path | str,
        enabled: bool = True,
        volume: float = 1.0,
    ) -> None:
        self.audio_dir = Path(audio_dir)
        self.enabled = bool(enabled)
        self.volume = max(0.0, min(1.5, float(volume)))

        self._player = self._detect_player()
        self._lock = threading.Lock()
        self._event = threading.Event()
        self._stop_requested = False
        self._pending_files: Optional[List[Path]] = None
        self._current_proc: Optional[subprocess.Popen] = None

        if self.enabled and self._player is None:
            print("[VoiceNotifier Warning] No audio player (winsound / pw-play / ffplay / aplay) found. Audio disabled.")
            self.enabled = False
        elif self.enabled:
            wav_count = len(list(self.audio_dir.glob("*.wav"))) if self.audio_dir.exists() else 0
            print(
                f"[VoiceNotifier] Enabled via '{self._player}' | "
                f"Audio dir: {self.audio_dir} ({wav_count} clip(s) ready)"
            )

        self._worker = threading.Thread(target=self._run_loop, daemon=True, name="VoiceNotifier")
        if self.enabled:
            self._worker.start()

    @staticmethod
    def _detect_player() -> Optional[str]:
        if sys.platform == "win32" and winsound is not None:
            return "winsound"
        for cmd in ("pw-play", "ffplay", "aplay"):
            if shutil.which(cmd):
                return cmd
        return None

    def _build_cmd(self, wav_path: Path) -> List[str]:
        if self._player == "pw-play":
            return ["pw-play", f"--volume={self.volume:.2f}", str(wav_path)]
        if self._player == "ffplay":
            vol_pct = int(round(min(self.volume, 1.0) * 100))
            return [
                "ffplay",
                "-nodisp",
                "-autoexit",
                "-loglevel",
                "quiet",
                "-volume",
                str(vol_pct),
                str(wav_path),
            ]
        return ["aplay", "-q", str(wav_path)]

    def _terminate_current(self) -> None:
        if self._player == "winsound" and winsound is not None:
            try:
                winsound.PlaySound(None, winsound.SND_PURGE)
            except Exception:
                pass
            return
        proc = self._current_proc
        if proc is not None and proc.poll() is None:
            try:
                proc.terminate()
            except Exception:
                pass

    def speak(self, event_key: str) -> None:
        """Play a single pre-generated voice clip asynchronously (replaces any active clip)."""
        self.speak_sequence([event_key])

    def speak_sequence(self, event_keys: Sequence[str]) -> None:
        """Play one or more pre-generated voice clips in sequence asynchronously."""
        if not self.enabled or self._stop_requested:
            return

        files: List[Path] = []
        for key in event_keys:
            if not key:
                continue
            wav_path = self.audio_dir / f"{key}.wav"
            if wav_path.exists():
                files.append(wav_path)
            else:
                print(f"[VoiceNotifier Warning] Missing audio clip: {wav_path.name}")

        if not files:
            return

        with self._lock:
            self._pending_files = files
            self._terminate_current()
            self._event.set()

    def _run_loop(self) -> None:
        while not self._stop_requested:
            self._event.wait()
            if self._stop_requested:
                break

            with self._lock:
                self._event.clear()
                files = self._pending_files
                self._pending_files = None

            if not files:
                continue

            for wav_path in files:
                if self._stop_requested:
                    break
                # Stop sequence early if a newer announcement arrived
                with self._lock:
                    if self._pending_files is not None:
                        break
                    if self._player == "winsound" and winsound is not None:
                        proc = None
                    else:
                        try:
                            proc = subprocess.Popen(
                                self._build_cmd(wav_path),
                                stdout=subprocess.DEVNULL,
                                stderr=subprocess.DEVNULL,
                            )
                            self._current_proc = proc
                        except Exception as e:
                            print(f"[VoiceNotifier Error] Failed to play {wav_path.name}: {e}")
                            self._current_proc = None
                            break

                if self._player == "winsound" and winsound is not None:
                    try:
                        winsound.PlaySound(str(wav_path), winsound.SND_FILENAME)
                    except Exception as e:
                        print(f"[VoiceNotifier Error] Failed to play {wav_path.name} via winsound: {e}")
                        break
                    continue

                try:
                    proc.wait(timeout=15.0)
                except subprocess.TimeoutExpired:
                    try:
                        proc.kill()
                    except Exception:
                        pass
                finally:
                    with self._lock:
                        if self._current_proc is proc:
                            self._current_proc = None

    def cleanup(self) -> None:
        """Stop any playing audio and exit the background worker cleanly."""
        self._stop_requested = True
        with self._lock:
            self._pending_files = None
            self._terminate_current()
            self._event.set()


def _generate_clip_wav(text: str, wav_path: Path, lang: str = "vi") -> None:
    """Generate a clean 24 kHz mono WAV clip using gTTS (Google Vietnamese voice) + ffmpeg."""
    from gtts import gTTS

    mp3_path = wav_path.with_suffix(".mp3")
    tts = gTTS(text=text, lang=lang, slow=False)
    tts.save(str(mp3_path))

    # Convert to clean 24 kHz mono 16-bit PCM WAV (universal for pw-play / aplay / ffplay)
    ffmpeg_bin = shutil.which("ffmpeg")
    if not ffmpeg_bin:
        raise RuntimeError("ffmpeg is required to convert TTS audio to WAV.")

    cmd = [
        ffmpeg_bin,
        "-y",
        "-loglevel",
        "error",
        "-i",
        str(mp3_path),
        "-filter:a",
        "atempo=1.08",
        "-ar",
        "24000",
        "-ac",
        "1",
        "-c:a",
        "pcm_s16le",
        str(wav_path),
    ]
    subprocess.run(cmd, check=True)
    try:
        mp3_path.unlink(missing_ok=True)
    except Exception:
        pass


def generate_all_voice_clips(
    audio_dir: Path | str,
    overwrite: bool = False,
) -> int:
    """Generate all Vietnamese voice WAV clips into audio_dir (100% offline playback afterwards)."""
    target_dir = Path(audio_dir)
    target_dir.mkdir(parents=True, exist_ok=True)

    count = 0
    for key, text in VOICE_PHRASES.items():
        wav_path = target_dir / f"{key}.wav"
        if wav_path.exists() and not overwrite:
            continue
        print(f"[VoiceGen] Generating {wav_path.name}: {text}")
        _generate_clip_wav(text, wav_path)
        count += 1
    return count


if __name__ == "__main__":
    import argparse
    import config

    parser = argparse.ArgumentParser(description="Vietnamese Voice Notifier Generator & Tester")
    parser.add_argument("--generate", action="store_true", help="Generate all Vietnamese voice WAV clips")
    parser.add_argument("--overwrite", action="store_true", help="Overwrite existing WAV clips")
    parser.add_argument("--test", type=str, default=None, help="Play a clip key (e.g. checkin_success)")
    args = parser.parse_args()

    out_dir = getattr(config, "VOICE_AUDIO_DIR", Path(__file__).resolve().parent.parent / "assets" / "audio")
    if args.generate:
        n = generate_all_voice_clips(out_dir, overwrite=args.overwrite)
        print(f"[VoiceGen] Done! Generated {n} clip(s) in {out_dir}")
    if args.test:
        vn = VoiceNotifier(out_dir, enabled=True, volume=getattr(config, "VOICE_VOLUME", 1.0))
        vn.speak(args.test)
        import time
        time.sleep(4.0)
        vn.cleanup()
