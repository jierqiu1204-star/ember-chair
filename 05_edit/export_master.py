"""Re-encode the approved image sequence and stereo premix without overwriting them.
No extra Python packages are needed. Requires FFmpeg with libx264 and AAC.
"""
import argparse
import hashlib
from pathlib import Path
import shutil
import struct
import subprocess
import wave

ROOT = Path(__file__).resolve().parents[1]
SEQUENCE = ROOT / '04_render/S01'
MIX = ROOT / '06_audio/03_Master.wav'


def command(ffmpeg, destination):
    for frame in range(1, 601):
        path = SEQUENCE / f'Ember_{frame:04d}.png'
        with path.open('rb') as stream:
            head = stream.read(26)
        if head[:8] != b'\x89PNG\r\n\x1a\n' or struct.unpack('>IIBB', head[16:26]) != (1920, 1080, 16, 2):
            raise ValueError('Invalid image ' + path.name)
    with wave.open(str(MIX), 'rb') as audio:
        if audio.getparams()[:4] != (2, 2, 48000, 480000):
            raise ValueError('The premix should be 10 seconds of stereo PCM16 at 48 kHz')
    if destination.suffix.lower() != '.mp4' or destination.exists():
        raise ValueError('Use a new MP4 filename. Existing outputs will not be overwritten.')
    if not destination.parent.is_dir():
        raise ValueError('Create the destination directory first')
    return [
        str(ffmpeg), '-hide_banner', '-nostdin', '-loglevel', 'error', '-n', '-xerror',
        '-threads', '1', '-filter_threads', '1', '-filter_complex_threads', '1',
        '-framerate', '60', '-start_number', '1', '-i', str(SEQUENCE / 'Ember_%04d.png'),
        '-i', str(MIX), '-map', '0:v:0', '-map', '1:a:0', '-vf',
        'scale=out_color_matrix=bt709:out_range=tv:flags=lanczos+accurate_rnd+full_chroma_int,format=yuv420p',
        '-c:v', 'libx264', '-profile:v', 'high', '-pix_fmt', 'yuv420p', '-threads', '1',
        '-preset', 'slow', '-g', '60', '-video_track_timescale', '60000', '-colorspace', 'bt709',
        '-color_primaries', 'bt709', '-color_trc', 'iec61966-2-1', '-movflags', '+faststart',
        '-crf', '14', '-maxrate', '67M', '-bufsize', '120M', '-c:a', 'aac', '-b:a', '256k',
        '-ar', '48000', '-ac', '2', '-t', '10', str(destination)
    ]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path, help='A new .mp4 file, preferably outside this folder')
    parser.add_argument('--ffmpeg', default='ffmpeg', help='Path to the FFmpeg executable')
    args = parser.parse_args()
    binary = shutil.which(args.ffmpeg)
    if not binary:
        parser.error('FFmpeg not found. Supply --ffmpeg with its path.')
    destination = args.output.resolve()
    subprocess.run(command(binary, destination), check=True)
    print('exported', destination.name, 'sha256', hashlib.sha256(destination.read_bytes()).hexdigest())


if __name__ == '__main__':
    main()
