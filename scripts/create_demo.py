"""生成两小节合成音频和 MusicXML，用于安装验证，不代表真实钢琴录音。"""
import argparse
from array import array
import json
import math
from pathlib import Path
import sys
import wave
from xml.etree import ElementTree as ET


def create_demo(folder):
    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    rate = 44100
    notes = [('C', 4, 60), ('D', 4, 62), ('E', 4, 64), ('F', 4, 65),
             ('G', 4, 67), ('A', 4, 69), ('B', 4, 71), ('C', 5, 72)]
    samples = array('h')
    for _, _, midi in notes:
        frequency = 440 * 2 ** ((midi - 69) / 12)
        for i in range(rate // 2):
            t = i / rate
            envelope = min(1, t / .01) * math.exp(-5 * t) * min(1, (.5 - t) / .03)
            tone = sum(math.sin(2 * math.pi * frequency * h * t) / h ** 2 for h in range(1, 5))
            samples.append(round(12000 * envelope * tone))
    if sys.byteorder != 'little':
        samples.byteswap()
    with wave.open(str(folder / 'demo.wav'), 'wb') as output:
        output.setparams((1, 2, rate, 0, 'NONE', 'not compressed'))
        output.writeframes(samples.tobytes())

    root = ET.Element('score-partwise', version='4.0')
    part_list = ET.SubElement(root, 'part-list')
    score_part = ET.SubElement(part_list, 'score-part', id='P1')
    ET.SubElement(score_part, 'part-name').text = 'Piano'
    part = ET.SubElement(root, 'part', id='P1')
    for bar in range(2):
        measure = ET.SubElement(part, 'measure', number=str(bar + 1))
        if bar == 0:
            attributes = ET.SubElement(measure, 'attributes')
            ET.SubElement(attributes, 'divisions').text = '1'
            time = ET.SubElement(attributes, 'time')
            ET.SubElement(time, 'beats').text = '4'
            ET.SubElement(time, 'beat-type').text = '4'
            clef = ET.SubElement(attributes, 'clef')
            ET.SubElement(clef, 'sign').text = 'G'
            ET.SubElement(clef, 'line').text = '2'
            ET.SubElement(ET.SubElement(measure, 'direction'), 'sound', tempo='120')
        for step, octave, _ in notes[bar * 4:bar * 4 + 4]:
            note = ET.SubElement(measure, 'note')
            pitch = ET.SubElement(note, 'pitch')
            ET.SubElement(pitch, 'step').text = step
            ET.SubElement(pitch, 'octave').text = str(octave)
            ET.SubElement(note, 'duration').text = '1'
            ET.SubElement(note, 'type').text = 'quarter'
    ET.indent(root)
    ET.ElementTree(root).write(folder / 'demo.musicxml', encoding='utf-8', xml_declaration=True)
    config = dict(audio='demo.wav', score='demo.musicxml', offset_seconds=0,
                  sections={'demo': dict(start=1, end=2, changes=[])})
    (folder / 'review.json').write_text(json.dumps(config, indent=2) + '\n', encoding='utf-8')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out', type=Path, default=Path('songs/demo'))
    args = parser.parse_args()
    create_demo(args.out)
    print(args.out.resolve())
