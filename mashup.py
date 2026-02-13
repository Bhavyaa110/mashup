import os
import yt_dlp
from moviepy import VideoFileClip
from pydub import AudioSegment

FFMPEG_PATH = r"C:\Users\Bhavya\Downloads\ffmpeg-8.0.1-essentials_build\ffmpeg-8.0.1-essentials_build\bin"
FFMPEG_EXE = os.path.join(FFMPEG_PATH, "ffmpeg.exe")

os.environ["PATH"] += os.pathsep + FFMPEG_PATH

AudioSegment.converter = FFMPEG_EXE
AudioSegment.ffmpeg = FFMPEG_EXE
AudioSegment.ffprobe = os.path.join(FFMPEG_PATH, "ffprobe.exe")


def generate_mashup(singer, num_videos, duration, output_name):

    if num_videos <= 10:
        raise ValueError("Number of videos must be greater than 10")

    if duration <= 20:
        raise ValueError("Duration must be greater than 20 seconds")

    video_files = download_videos(singer, num_videos)
    audio_files = convert_to_audio(video_files)
    trimmed_files = trim_audio(audio_files, duration)
    merge_audio(trimmed_files, output_name)

    cleanup(video_files)
    cleanup(audio_files)


def download_videos(singer, num_videos):

    ydl_opts = {
        'format': 'best',
        'outtmpl': 'video_%(id)s.%(ext)s',
        'noplaylist': True,
        'quiet': True,
        'ignoreerrors': True
    }

    downloaded_files = []

    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        search_query = f"ytsearch{num_videos}:{singer} songs"
        result = ydl.extract_info(search_query, download=True)

        if result and 'entries' in result:
            for entry in result['entries']:
                if entry:
                    filename = f"video_{entry['id']}.{entry['ext']}"
                    downloaded_files.append(filename)

    if not downloaded_files:
        raise Exception("No videos downloaded")

    return downloaded_files


def convert_to_audio(video_files):

    audio_files = []

    for video in video_files:
        clip = VideoFileClip(video)
        audio_file = video.rsplit(".", 1)[0] + ".mp3"

        clip.audio.write_audiofile(audio_file, logger=None)
        clip.close()

        audio_files.append(audio_file)

    return audio_files


def trim_audio(audio_files, duration):

    trimmed_files = []

    for file in audio_files:
        audio = AudioSegment.from_file(file)
        trimmed = audio[:duration * 1000]

        trimmed.export(file, format="mp3")
        trimmed_files.append(file)

    return trimmed_files


def merge_audio(audio_files, output_name):

    combined = AudioSegment.empty()

    for file in audio_files:
        audio = AudioSegment.from_mp3(file)
        combined += audio

    combined.export(output_name, format="mp3")


def cleanup(files):

    for file in files:
        if os.path.exists(file):
            os.remove(file)
