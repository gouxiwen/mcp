import asyncio
import argparse
import json
import sys
from pathlib import Path

process = None
async def communicate_with_server(command):
    # 启动服务器作为子进程
    global process
    # 使用传入的命令启动子进程
    process = await asyncio.create_subprocess_exec(
        *command,
        stdin=asyncio.subprocess.PIPE,
        stdout=asyncio.subprocess.PIPE,
        stderr=asyncio.subprocess.PIPE
    )

    # 创建任务来读取服务器的stderr输出
    async def read_stderr():
        while True:
            line = await process.stderr.readline()
            if not line:
                break
            print(f"Server stderr: {line.decode().strip()}")

    # 启动读取stderr的任务
    asyncio.create_task(read_stderr())
    # 等待服务器启动完成
    await asyncio.sleep(1)


    # # 发送消息给服务器
    await test_quest()
    # 读取服务器的响应，添加超时处理
    try:
        response_line = await asyncio.wait_for(process.stdout.readline(), timeout=5.0)
        if response_line:
            response_text = response_line.decode().strip()
            try:
                response = json.loads(response_text)
                print(f"Received response from server: {response}")
            except json.JSONDecodeError as e:
                print(f"JSON decode error: {e}, response: {response_text}")
    except asyncio.TimeoutError:
        print("Timeout: No response received from server within 5 seconds")
    # 关闭子进程
    process.stdin.close()
    await process.wait()

async def test_quest():
    # 每隔1s给服务器发送一条消息，发三条
    for i in range(3):
        await asyncio.sleep(1)
        message = {"method": "add", "args": [i, i + 1]}
        print("Sending message to server:", message)
        message_json = json.dumps(message) + "\n"
        process.stdin.write(message_json.encode())
        await process.stdin.drain()

if __name__ == "__main__":
    # 解析命令行参数
    parser = argparse.ArgumentParser(description='Test MCP server client')
    parser.add_argument('command', type=str, nargs='+',
                        help='Command to start the server (e.g., "python server.py" or "node server.js")')
    args = parser.parse_args()

    # 运行客户端
    asyncio.run(communicate_with_server(args.command))
    
