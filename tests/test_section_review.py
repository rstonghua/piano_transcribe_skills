import importlib.util
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from xml.etree import ElementTree as ET
import zipfile

ROOT = Path(__file__).resolve().parents[1]
CLI = ROOT / 'tools/校对可参考使用脚本/section_review.py'
spec = importlib.util.spec_from_file_location('demo', ROOT / 'scripts/create_demo.py')
demo = importlib.util.module_from_spec(spec)
spec.loader.exec_module(demo)


class ReviewWorkflowTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.base = Path(self.temp.name)
        self.song = self.base / '曲目 含空格'
        demo.create_demo(self.song)
        self.config = self.song / 'review.json'

    def run_cli(self, *args):
        return subprocess.run([sys.executable, str(CLI), str(self.config), *args],
                              cwd=self.base, capture_output=True, text=True, encoding='utf-8',
                              env={**os.environ, 'PYTHONIOENCODING': 'utf-8'})

    def update_config(self, **fields):
        data = json.loads(self.config.read_text(encoding='utf-8'))
        data.update(fields)
        self.config.write_text(json.dumps(data), encoding='utf-8')

    def test_init_keeps_paths_relative_after_moving_song(self):
        self.config = self.song / 'new.json'
        result = self.run_cli('init', '--audio', str(self.song / 'demo.wav'),
                              '--score', str(self.song / 'demo.musicxml'), '--end', '2')
        self.assertEqual(result.returncode, 0, result.stderr)
        data = json.loads(self.config.read_text(encoding='utf-8'))
        self.assertEqual(data['audio'], 'demo.wav')
        moved = self.base / '搬移后'
        shutil.move(str(self.song), moved)
        self.config = moved / 'new.json'
        result = self.run_cli('compare', '主歌', str(moved / 'demo.musicxml'))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn('段外有变化的小节：无', result.stdout)

    def test_plan_maps_printed_pickup_to_physical_measure(self):
        path = self.song / 'demo.musicxml'
        tree = ET.parse(path)
        bars = tree.findall('./part/measure')
        bars[0].set('number', '0')
        bars[1].set('number', '1')
        for note in bars[0].findall('note')[1:]:
            bars[0].remove(note)
        tree.write(path, encoding='utf-8')
        self.update_config(sections={'demo': {'start': 1, 'end': 1, 'changes': [
            {'bar': 1, 'events': [[['C4', 'E4'], '1/4']]}
        ]}})
        result = self.run_cli('plan', 'demo')
        self.assertEqual(result.returncode, 0, result.stderr)
        params = json.loads(result.stdout)['sequence'][0]['params']
        self.assertEqual(params['measure'], 2)
        self.assertEqual(params['notation'], '[C4 E4]:1/4')

    def test_compare_reports_outside_edit_with_exit_two(self):
        self.update_config(sections={'demo': {'start': 1, 'end': 1}})
        revised = self.song / 'changed.musicxml'
        tree = ET.parse(self.song / 'demo.musicxml')
        tree.find("./part/measure[@number='2']/note/pitch/step").text = 'F'
        tree.write(revised, encoding='utf-8')
        result = self.run_cli('compare', 'demo', str(revised))
        self.assertEqual(result.returncode, 2, result.stderr)
        self.assertIn('段外有变化的小节：2', result.stdout)

    def test_reads_compressed_musicxml(self):
        path = self.song / 'demo.mxl'
        with zipfile.ZipFile(path, 'w') as archive:
            archive.writestr('META-INF/container.xml',
                             '<container><rootfiles><rootfile full-path="score.xml"/></rootfiles></container>')
            archive.write(self.song / 'demo.musicxml', 'score.xml')
        self.update_config(score='demo.mxl')
        result = self.run_cli('compare', 'demo', str(self.song / 'demo.musicxml'))
        self.assertEqual(result.returncode, 0, result.stderr)

    @unittest.skipUnless(shutil.which('ffmpeg'), 'FFmpeg must be on PATH for audio integration test')
    def test_analyze_decodes_audio_and_follows_score_tempo(self):
        report = self.song / 'report.txt'
        result = self.run_cli('analyze', 'demo', '--out', str(report))
        self.assertEqual(result.returncode, 0, result.stderr)
        text = report.read_text(encoding='utf-8')
        self.assertIn('第 2 小节（MCP 2），录音 2.000 秒', text)
        self.assertIn('C4', text)
        self.assertIn('低/中/高', text)


if __name__ == '__main__':
    unittest.main()
