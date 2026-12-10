"""按谱面小节和录音位置校对钢琴段落。详见同目录的使用说明.md。"""
import argparse
import bisect
import json
import os
import shutil
import subprocess
import tempfile
import zipfile
from dataclasses import dataclass
from fractions import Fraction as F
from pathlib import Path
from xml.etree import ElementTree as ET


@dataclass
class Bar:
    label: str
    index: int
    start: F
    length: F
    events: list
    staff_base: int
    system_start: bool


def executable(config, key, names):
    if key in config:
        return str((config['_dir'] / config[key]).resolve())
    for name in names:
        match = shutil.which(name)
        if match:
            return match
    raise ValueError('请在配置中指定 ' + key + ' 的可执行文件路径')


def score_xml(path, config):
    suffix = path.suffix.lower()
    if suffix in ('.mscz', '.mscx'):
        app = executable(config, 'musescore', ['MuseScore4', 'mscore', 'musescore'])
        with tempfile.TemporaryDirectory() as folder:
            xml = Path(folder) / 'score.musicxml'
            subprocess.run([app, '-o', str(xml), str(path)], check=True)
            return ET.parse(str(xml)).getroot()
    if suffix == '.mxl':
        with zipfile.ZipFile(path) as archive:
            manifest = ET.fromstring(archive.read('META-INF/container.xml'))
            item = next(e for e in manifest.iter() if e.tag.split('}')[-1] == 'rootfile')
            return ET.fromstring(archive.read(item.attrib['full-path']))
    return ET.parse(str(path)).getroot()


def pitch(node, step, alter):
    accidental = int(node.findtext(alter, '0'))
    return node.findtext(step) + ('#' * accidental if accidental >= 0 else 'b' * -accidental)


def read_score(path, config):
    root = score_xml(path, config)
    for node in root.iter():
        node.tag = node.tag.split('}')[-1]
    if root.tag != 'score-partwise':
        raise ValueError('需要分部格式的 MusicXML 或 MuseScore 乐谱')
    parts = root.findall('part')
    selected = config.get('part', parts[0].get('id'))
    part = next((p for p in parts if p.get('id') == selected), None)
    if part is None:
        raise ValueError('找不到声部 ' + selected)
    staff_base = sum(max([1] + [int(n.text) for n in p.findall('.//attributes/staves')])
                     for p in parts[:parts.index(part)])
    divisions = 1
    position = F(0)
    nominal = F(1)
    score, tempos = [], {}
    for index, measure in enumerate(part.findall('measure'), 1):
        cursor = last_onset = extent = F(0)
        events = []
        for el in measure:
            if el.tag == 'attributes':
                divisions = int(el.findtext('divisions', str(divisions)))
                time = el.find('time')
                if time is not None and time.find('beats') is not None:
                    nominal = sum(F(sum(map(int, b.text.split('+'))), int(u.text))
                                  for b, u in zip(time.findall('beats'), time.findall('beat-type')))
                continue
            duration = F(el.findtext('duration', '0')) / (divisions * 4)
            offset = F(el.findtext('offset', '0')) / (divisions * 4)
            staff, voice = el.findtext('staff', '1'), el.findtext('voice', '1')
            if el.tag == 'backup':
                cursor -= duration
            elif el.tag == 'forward':
                cursor += duration
            elif el.tag in ('direction', 'sound'):
                sound = el if el.tag == 'sound' else el.find('sound')
                if sound is not None and 'tempo' in sound.attrib:
                    tempos[position + cursor + offset] = float(sound.get('tempo'))
            elif el.tag == 'harmony':
                n = el.find('root')
                if n is not None:
                    name = pitch(n, 'root-step', 'root-alter')
                    kind = el.find('kind')
                    if kind is not None:
                        name += ' ' + (kind.get('text') or kind.text or '')
                    bass = el.find('bass')
                    if bass is not None:
                        name += '/' + pitch(bass, 'bass-step', 'bass-alter')
                    events.append((cursor + offset, staff, '', '和弦 ' + name.strip(), F(0), ''))
            elif el.tag == 'note':
                chord = el.find('chord') is not None
                if not chord:
                    last_onset = cursor
                    cursor += duration
                p = el.find('pitch')
                name = '休止' if p is None else pitch(p, 'step', 'alter') + p.findtext('octave')
                ties = ','.join(sorted(t.get('type', '') for t in el.findall('tie')))
                if el.find('grace') is not None:
                    name += '(倚音)'
                events.append((last_onset, staff, voice, name, duration, ties))
                extent = max(extent, last_onset + duration)
            extent = max(extent, cursor)
        length = extent or nominal
        new_system = any(p.get('new-system') == 'yes' or p.get('new-page') == 'yes'
                         for p in measure.findall('print'))
        score.append(Bar(measure.get('number', str(index)), index, position, length,
                         sorted(events), staff_base, index == 1 or new_system))
        position += length
    return score, tempos


def find_bar(score, label):
    matches = [b for b in score if b.label == str(label)]
    if len(matches) != 1:
        raise ValueError('小节号缺失或重复，请核对 MusicXML 小节编号：' + str(label))
    return matches[0]


def section_bars(score, section):
    first = find_bar(score, section['start']).index
    last = find_bar(score, section['end']).index
    if first > last:
        raise ValueError('段落终点早于起点')
    return score[first - 1:last]


def timeline(score, tempos, config, section):
    marks = dict(tempos)
    marks.setdefault(F(0), float(config.get('bpm', 120)))
    pos, secs, rates = [], [], []
    for point, bpm in sorted(marks.items()):
        if bpm <= 0:
            raise ValueError('速度必须大于零')
        secs.append(secs[-1] + float(point - pos[-1]) * rates[-1] if pos else 0.0)
        pos.append(point)
        rates.append(240.0 / bpm)

    def nominal(point):
        i = bisect.bisect_right(pos, point) - 1
        return secs[i] + float(point - pos[i]) * rates[i]

    anchors = []
    for anchor in section.get('anchors', config.get('anchors', [])):
        bar = find_bar(score, anchor['bar'])
        offset = F(str(anchor.get('offset', 0)))
        if not 0 <= offset <= bar.length:
            raise ValueError('录音锚点超出小节 ' + bar.label)
        anchors.append((nominal(bar.start + offset), float(anchor['seconds'])))
    anchors.sort()
    for a, b in zip(anchors, anchors[1:]):
        if a[0] >= b[0] or a[1] >= b[1]:
            raise ValueError('录音锚点须按谱面和录音时间同时递增')

    def seconds(point):
        t = nominal(point)
        if not anchors:
            return t + float(config.get('offset_seconds', 0))
        i = bisect.bisect_right(anchors, (t, float('inf')))
        if i == 0 or i == len(anchors):
            a, sec = anchors[0 if i == 0 else -1]
            return sec + t - a
        a, sa = anchors[i - 1]
        b, sb = anchors[i]
        return sa + (t - a) * (sb - sa) / (b - a)
    return seconds


def audio_rows(config, selected, seconds):
    import numpy as np
    from scipy.signal import find_peaks

    rate, window, fft_size = 22050, 3072, 16384
    grid = F(str(config.get('grid', '1/16')))
    if grid <= 0:
        raise ValueError('采样网格须大于零')
    begin = max(0, seconds(selected[0].start) - .3)
    end = seconds(selected[-1].start + selected[-1].length)
    ff = executable(config, 'ffmpeg', ['ffmpeg'])
    command = [ff, '-v', 'error', '-ss', str(begin), '-i', str(config['_dir'] / config['audio']),
               '-t', str(max(.3, end - begin + .3)), '-f', 'f32le', '-ac', '2', '-ar', str(rate), '-']
    data = np.frombuffer(subprocess.check_output(command), np.float32).reshape(-1, 2)
    taper = np.hanning(window)[:, None]
    padded = np.pad(data, ((window, window), (0, 0)), mode='constant')
    # 用短窗频谱的正向变化找局部起音，立体声按能量合并。
    hop, short = 110, 512
    onsets = []
    previous = np.zeros(short // 2 + 1)
    short_taper = np.hanning(short)[:, None]
    for i in range(0, len(data), hop):
        start = window + i - short // 2
        spec = np.linalg.norm(np.fft.rfft(padded[start:start + short] * short_taper, axis=0), axis=1)
        level = np.log1p(spec)
        onsets.append(np.maximum(0, level - previous).sum())
        previous = level
    peaks = np.array([], dtype=int)
    if onsets:
        peaks = find_peaks(onsets, prominence=max(.12, float(np.median(onsets))),
                           distance=max(1, round(.025 * rate / hop)))[0]
    attacks = begin + peaks * hop / rate
    def spectrum(t):
        i = round((t - begin) * rate) + window // 2
        frame = padded[i:i + window]
        if len(frame) != window or i < 0:
            return np.zeros(128)
        spec = np.linalg.norm(np.fft.rfft(frame * taper, n=fft_size, axis=0), axis=1)
        bins = find_peaks(spec)[0]
        freq = bins * rate / fft_size
        valid = (freq >= 26) & (freq < 4300)
        midi = 69 + 12 * np.log2(freq[valid] / 440)
        keys = np.rint(midi).astype(int)
        use = abs(midi - keys) < np.where(keys < 45, .48, .37)
        energy = np.zeros(128)
        np.maximum.at(energy, keys[use], spec[bins[valid][use]])
        return energy

    names = 'C C# D D# E F F# G G# A A# B'.split()
    for bar in selected:
        yield '\n第 {} 小节（MCP {}），录音 {:.3f} 秒'.format(bar.label, bar.index, seconds(bar.start))
        for offset, staff, voice, note, duration, tie in bar.events:
            yield '  谱 {}  谱表{} 声部{}  {}  {} {}'.format(offset, staff, voice or '—', note, duration or '', tie).rstrip()
        grid_points = {grid * k for k in range(int(-(-bar.length // grid)))}
        grid_points.update(e[0] for e in bar.events if 0 <= e[0] < bar.length)
        for offset in sorted(grid_points):
            t = seconds(bar.start + offset)
            idx = round((t - begin) * rate)
            if idx < 0 or idx >= len(data):
                yield '  {}  {:.3f} 秒  超出录音范围'.format(offset, t)
                continue
            # 缩短快速乐段的分析窗间距，使相邻十六分音符的起音较少混入。
            grid_seconds = seconds(bar.start + offset + grid) - t
            scale = min(1., grid_seconds / .100)
            change = (spectrum(t + .060 * scale) + spectrum(t + .115 * scale)) / 2 - .98 * spectrum(t - .085 * scale)
            sample = data[idx:idx + 550]
            rms = np.sqrt(np.mean(sample ** 2))
            groups = []
            for lo, hi in [(21, 56), (56, 72), (72, 109)]:
                ranked = sorted(range(lo, hi), key=lambda n: -change[n])[:3]
                groups.append(' '.join('{}{}({:.0f})'.format(names[n % 12], n // 12 - 1, change[n])
                                       for n in ranked if change[n] >= 1) or '—')
            radius = min(.080, grid_seconds / 2)
            nearby = attacks[np.searchsorted(attacks, t - radius):np.searchsorted(attacks, t + radius)]
            timing = '—' if not len(nearby) else '{:+.0f}ms'.format(1000 * (nearby[np.argmin(abs(nearby - t))] - t))
            yield '  {}  {:.3f} 秒  起音 {}  RMS {:.4f}  低/中/高  {}'.format(offset, t, timing, rms, ' | '.join(groups))


def make_plan(selected, changes):
    steps = []
    for item in changes:
        bar = find_bar(selected, item['bar'])
        off = F(str(item.get('offset', 0)))
        if not 0 <= off < bar.length:
            raise ValueError('修改起点超出了小节 ' + bar.label)
        params = dict(measure=bar.index, staff=bar.staff_base + int(item.get('staff', 0)), offset=str(off))
        if 'events' in item:
            tokens = []
            total = F(0)
            for pitches, value in item['events']:
                dur = F(str(value))
                if dur <= 0 or (dur * 128).denominator != 1:
                    raise ValueError('MCP 普通音符时值须为正的 1/128 整数倍；连音组需用 add_tuplet')
                if isinstance(pitches, list):
                    pitches = '[' + ' '.join(pitches) + ']'
                tokens.append('{}:{}/{}'.format(pitches, dur.numerator, dur.denominator))
                total += dur
            if not tokens or bar.start + off + total > selected[-1].start + selected[-1].length:
                raise ValueError('修改为空或延伸到了段落外')
            params.update(voice=int(item.get('voice', 0)), notation=' '.join(tokens))
            action = 'writeVoice'
        elif item.get('chord'):
            action = 'addChordSymbol'
            params['text'] = item['chord']
        elif item.get('chord') == '':
            action = 'removeMarking'
            params['kind'] = 'chordSymbol'
        else:
            raise ValueError('修改须指定 events 或 chord')
        steps.append(dict(action=action, params=params))
    return dict(sequence=steps, atomic=True)


def main():
    parser = argparse.ArgumentParser(description='按歌曲段落分析音频，生成 MuseScore MCP 修改清单或比对校前校后谱面')
    parser.add_argument('config', type=Path, help='歌曲 JSON 配置')
    sub = parser.add_subparsers(dest='action', required=True)
    init = sub.add_parser('init', help='为新歌创建一份配置')
    init.add_argument('--audio', type=Path, required=True)
    init.add_argument('--score', type=Path, required=True)
    init.add_argument('--name', default='主歌')
    init.add_argument('--start', default='1')
    init.add_argument('--end', required=True)
    sub.add_parser('list', help='列出段落')
    for action, help_text in [('analyze','对照录音和原谱'), ('plan','生成已选改法的 MCP 参数'), ('compare','比较校前与校后谱面')]:
        command = sub.add_parser(action, help=help_text)
        command.add_argument('section', help='配置中的段落名称')
        command.add_argument('--out', type=Path, help='输出 UTF-8 文件；默认打印')
        if action == 'compare':
            command.add_argument('revised', type=Path, help='校后谱面路径')
            command.add_argument('--bars-per-system', type=int, help='同时检查校后谱面的每行小节数')
    args = parser.parse_args()
    if args.action == 'init':
        def relative(path):
            try:
                return os.path.relpath(str(path.resolve()), str(args.config.resolve().parent))
            except ValueError:  # Windows 跨盘路径
                return str(path.resolve())
        template = dict(audio=relative(args.audio), score=relative(args.score), offset_seconds=0,
                        sections={args.name: dict(start=args.start, end=args.end, changes=[])})
        with args.config.open('x', encoding='utf-8') as output:
            json.dump(template, output, ensure_ascii=False, indent=2)
        print(args.config.resolve())
        return
    config = json.loads(args.config.read_text(encoding='utf-8-sig'))
    config['_dir'] = args.config.resolve().parent
    sections = config['sections']
    if args.action == 'list':
        for name, section in sections.items():
            print('{}  {}–{}'.format(name, section['start'], section['end']))
        return
    if args.section not in sections:
        parser.error('未知段落，可选：' + '、'.join(sections))
    score, tempos = read_score(config['_dir'] / config['score'], config)
    section = sections[args.section]
    selected = section_bars(score, section)
    outside = []
    bad_rows = []
    if args.action == 'analyze':
        seconds = timeline(score, tempos, config, section)
        result = '\n'.join(audio_rows(config, selected, seconds))
    elif args.action == 'plan':
        result = json.dumps(make_plan(selected, section.get('changes', [])), ensure_ascii=False, indent=2)
    else:
        revised, _ = read_score(args.revised.resolve(), config)
        if [b.label for b in score] != [b.label for b in revised]:
            parser.error('小节数量或编号已变，无法逐小节对应')
        changes = [b for a, b in zip(score, revised) if a.events != b.events or a.length != b.length]
        inside = [b.label for b in changes if selected[0].index <= b.index <= selected[-1].index]
        outside = [b.label for b in changes if not selected[0].index <= b.index <= selected[-1].index]
        result = '段内音符、时值、延音或和弦有变化的小节：' + ('、'.join(inside) or '无')
        result += '\n段外有变化的小节：' + ('、'.join(outside) or '无')
        if args.bars_per_system is not None:
            target = args.bars_per_system
            if target < 1:
                parser.error('--bars-per-system 应大于零')
            starts = [b.index for b in revised if b.system_start] + [len(revised) + 1]
            for i, (start, stop) in enumerate(zip(starts, starts[1:])):
                count = stop - start
                if count != target and (i < len(starts) - 2 or count > target):
                    bad_rows.append('第 {} 小节起，共 {} 小节'.format(revised[start-1].label, count))
            result += '\n按谱面换行标记检查每行 {} 小节（末行可较短）：{}'.format(target, '；'.join(bad_rows) or '通过')
    if args.out:
        args.out.write_text(result + '\n', encoding='utf-8')
    else:
        print(result)
    if outside or bad_rows:
        raise SystemExit(2)


if __name__ == '__main__':
    main()
