import os
from pathlib import Path

import yt_dlp
from pydub import AudioSegment


DOWNLOAD_DIR = Path("downloads")
DOWNLOAD_DIR.mkdir(parents=True, exist_ok=True)


def download_youtube_audio(url: str) -> str:
    """
    Download YouTube audio and convert it to WAV.
    Does not access Chrome or browser cookies.
    """
    output_template = str(DOWNLOAD_DIR / "%(id)s.%(ext)s")

    ydl_opts = {
        "format": "bestaudio/best",
        "outtmpl": output_template,
        "postprocessors": [
            {
                "key": "FFmpegExtractAudio",
                "preferredcodec": "wav",
            }
        ],
        "noplaylist": True,
        "quiet": False,
        "no_warnings": False,
        "overwrites": False,
    }

    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=True)

            video_id = info.get("id")
            if not video_id:
                raise RuntimeError("Could not identify the YouTube video.")

            wav_path = DOWNLOAD_DIR / f"{video_id}.wav"

            if wav_path.is_file():
                return str(wav_path.resolve())

            # Fallback: find a WAV generated for this video.
            candidates = list(DOWNLOAD_DIR.glob(f"{video_id}*.wav"))
            if candidates:
                return str(candidates[0].resolve())

            raise FileNotFoundError(
                "Audio download completed, but the WAV file was not found. "
                "Check the FFmpeg installation and terminal logs."
            )

    except Exception as exc:
        raise RuntimeError(
            f"YouTube audio download failed: {exc}\n\n"
            "Try updating yt-dlp and checking FFmpeg. "
            "If YouTube requires sign-in, try uploading an audio/video "
            "file you are authorized to use instead."
        ) from exc


def convert_to_wav(input_path: str) -> str:
    """Convert a local audio/video file to mono 16 kHz WAV."""
    input_file = Path(input_path)

    if not input_file.is_file():
        raise FileNotFoundError(f"Input file not found: {input_path}")

    output_path = input_file.with_name(
        f"{input_file.stem}_converted.wav"
    )

    try:
        audio = AudioSegment.from_file(str(input_file))
        audio = audio.set_channels(1).set_frame_rate(16000)
        audio.export(str(output_path), format="wav")
    except Exception as exc:
        raise RuntimeError(
            f"Could not convert the file to WAV: {exc}. "
            "Check that FFmpeg is installed correctly."
        ) from exc

    return str(output_path.resolve())


def chunk_audio(
    wav_path: str,
    chunk_minutes: int = 10,
) -> list[str]:
    """Split a WAV file into chunks for transcription."""
    if chunk_minutes <= 0:
        raise ValueError("chunk_minutes must be greater than zero.")

    if not os.path.isfile(wav_path):
        raise FileNotFoundError(f"WAV file not found: {wav_path}")

    audio = AudioSegment.from_wav(wav_path)
    chunk_ms = chunk_minutes * 60 * 1000
    chunks = []

    for index, start in enumerate(range(0, len(audio), chunk_ms)):
        chunk = audio[start : start + chunk_ms]

        chunk_path = (
            f"{os.path.splitext(wav_path)[0]}_chunk_{index}.wav"
        )

        chunk.export(chunk_path, format="wav")
        chunks.append(chunk_path)

    if not chunks:
        raise RuntimeError("No audio chunks were created.")

    return chunks


def process_input(source: str) -> list[str]:
    """Process a YouTube URL or local audio/video file."""
    source = source.strip()

    if not source:
        raise ValueError("Please provide a YouTube URL or file path.")

    if source.startswith(("http://", "https://")):
        print("Downloading YouTube audio...")
        wav_path = download_youtube_audio(source)
    else:
        print("Converting local audio/video...")
        wav_path = convert_to_wav(source)

    print("Splitting audio into chunks...")
    chunks = chunk_audio(wav_path)

    print(f"Audio ready: {len(chunks)} chunk(s) created.")
    return chunks
