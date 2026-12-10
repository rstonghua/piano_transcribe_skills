"""为当前 checkout 生成 Codex MCP 配置；不修改用户配置。"""
import json
import os
from pathlib import Path


def main():
    root = Path(__file__).resolve().parents[1]
    executable = root / '.venv-mcp' / ('Scripts/python.exe' if os.name == 'nt' else 'bin/python')
    server = root / 'tools/mcp-musescore/mcp-musescore-main/server.py'
    # JSON 字符串的转义也适用于这里的 TOML basic string。
    quote = lambda path: json.dumps(str(path), ensure_ascii=False)
    print('[mcp_servers.musescore]')
    print('command = ' + quote(executable))
    print('args = [' + quote(server) + ']')
    print('cwd = ' + quote(server.parent))
    print('startup_timeout_sec = 30')
    print('[mcp_servers.musescore.env]')
    print('PYTHONIOENCODING = "utf-8"')


if __name__ == '__main__':
    main()
