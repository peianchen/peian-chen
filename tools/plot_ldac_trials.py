"""Render the portfolio figure from the public 2026-11-28 XM6 trial record."""
import argparse
import hashlib
import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


def render(record, output):
    data = record.read_bytes().replace(b'\r\n', b'\n')
    blob = b'blob ' + str(len(data)).encode() + b'\0' + data
    if hashlib.sha1(blob).hexdigest() != '4b2bd07e3527ecd60ee9e960971235a83783761f':
        raise ValueError('Figure labels refer to the public November 28 trial record.')
    rows = json.loads(data)
    scale = 2
    canvas = Image.new('RGB', (1080 * scale, 604 * scale), '#f8fafc')
    draw = ImageDraw.Draw(canvas)
    win = Path('C:/Windows/Fonts')
    linux = Path('/usr/share/fonts/truetype/dejavu')
    regular, bold = ((win/'segoeui.ttf', win/'segoeuib.ttf') if (win/'segoeui.ttf').is_file()
                     else (linux/'DejaVuSans.ttf', linux/'DejaVuSans-Bold.ttf'))

    def label(x, y, value, size=19, color='#172c44', heavy=False, anchor='lm'):
        font = ImageFont.truetype(str(bold if heavy else regular), size * scale)
        draw.text((x * scale, y * scale), value, font=font, fill=color, anchor=anchor)

    def rect(x, y, w, h, color):
        draw.rectangle((round(x*scale), round(y*scale), round((x+w)*scale),
                        round((y+h)*scale)), fill=color)

    label(32, 37, 'Source audio read by the sender', 32, heavy=True)
    label(32, 80, 'WH-1000XM6  /  96 kHz stereo  /  LDAC 990 kbps  /  28 Nov 2026', 18)
    label(32, 133, 'TRIAL', 15, heavy=True)
    label(252, 133, 'SHARE OF SOURCE READ', 15, heavy=True)
    label(646, 133, 'READ (s)', 15, heavy=True)
    label(794, 133, 'SENDER OUTCOME', 15, heavy=True)
    lookup = {
        'baseline': ('Baseline', 'Timeout'),
        'trace-cpu': ('WPR setup', 'Not started'),
        'captured-switch': ('Scheduler trace', 'Timeout'),
        'quiet-repeat-a': ('Retest A', 'Headset close'),
        'quiet-repeat-b': ('Retest B', 'Complete'),
        'full-aria': ('Full recording', 'Timeout'),
        'full-aria-retry': ('Cold-start retry', 'Timeout'),
    }
    left, width = 252, 324
    rate = rows['recording']['sample_rate_hz']
    for i, trial in enumerate(rows['trials']):
        if i in (0, 5):
            y = 171 if i == 0 else 438
            rect(32, y-14, 1015, 30, '#e6edf3')
            duration = trial['expected_source_frames'] / rate
            label(44, y, f'{"EXCERPT" if i == 0 else "FULL RECORDING"}   /   {duration:g} s source', 16, heavy=True)
        y = 213 + i*44 + (48 if i >= 5 else 0)
        name, outcome = lookup[trial['lab_case']]
        label(44, y, name)
        playback = trial.get('playback')
        if playback and playback.get('source_frames') is not None:
            fraction = playback['source_frames'] / trial['expected_source_frames']
            assert 0 <= fraction <= 1
            rect(left, y-6, width, 12, '#d9e2e9')
            color = '#147f87' if trial['sender_complete'] else '#386a9f'
            rect(left, y-6, width*fraction, 12, color)
            label(631, y, f'{fraction:.1%}', 16, anchor='rm')
            label(646, y, f"{playback['source_frames'] / rate:.3f}")
        else:
            label(left, y, 'No audio sent', 17, '#53657b')
            label(646, y, 'n/a')
        label(794, y, outcome, heavy=bool(trial.get('sender_complete')))
    rect(32, 552, 1015, 1, '#bccbd8')
    label(32, 577, '100% = all source frames read; not a headset packet-delivery or audio-quality measurement.', 18)
    canvas.save(output, optimize=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('record', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    render(args.record, args.output)
