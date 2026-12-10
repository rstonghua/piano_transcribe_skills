"""验证 MCP 服务启动和所需工具注册；不连接或修改 MuseScore 乐谱。"""
import asyncio
from pathlib import Path
import sys
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


async def main():
    root = Path(__file__).resolve().parents[1]
    server = root / 'tools/mcp-musescore/mcp-musescore-main/server.py'
    params = StdioServerParameters(command=sys.executable, args=[str(server)], cwd=str(server.parent))
    async with stdio_client(params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            response = await session.list_tools()
            names = {tool.name for tool in response.tools}
            required = {'connect_to_musescore', 'get_score', 'write_voice', 'replace_section',
                        'process_sequence', 'add_text', 'export_score', 'check_score',
                        'set_measures_per_system'}
            missing = required - names
            if missing:
                raise RuntimeError('MCP 缺少流程需要的工具：' + ', '.join(sorted(missing)))
            print(f'MCP initialization OK: {len(names)} tools; required tools present.')
            print('尚未验证 MuseScore 插件连接。请在目标谱运行插件后执行 README 中的连接检查。')


if __name__ == '__main__':
    asyncio.run(main())
