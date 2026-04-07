import logging
import sys

logger = logging.getLogger(__name__)
# 配置logger将日志输出到stderr
handler = logging.StreamHandler(sys.stderr)
handler.setFormatter(logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s'))
logger.addHandler(handler)
logger.setLevel(logging.INFO)

# 添加一个自定义的print函数，将输出重定向到父进程
def parent_print(*args, **kwargs):
    """将输出重定向到父进程的stderr"""
    print(*args, file=sys.stderr, **kwargs)

# 覆盖内置的print函数
print = parent_print
import sys
from contextlib import asynccontextmanager
from io import TextIOWrapper
import json

import anyio
from anyio.streams.memory import MemoryObjectReceiveStream, MemoryObjectSendStream

# 将io处理函数包装为上下文管理器，以便在with语句中使用
@asynccontextmanager
async def stdio_server():
    # 将标准输入流（sys.stdin）转换为一个异步文件对象，并使用UTF-8编码
    stdin = anyio.wrap_file(TextIOWrapper(sys.stdin.buffer, encoding="utf-8"))
    stdout = anyio.wrap_file(TextIOWrapper(sys.stdout.buffer, encoding="utf-8"))
    # 定义两个内存流用来在不同模块间传递消息，一个用来接收消息(接收请求)，一个用来发送消息（发送响应）
    read_stream: MemoryObjectReceiveStream[str | Exception]
    read_stream_writer: MemoryObjectSendStream[str | Exception]

    write_stream: MemoryObjectSendStream[str]
    write_stream_reader: MemoryObjectReceiveStream[str]

    read_stream_writer, read_stream = anyio.create_memory_object_stream(0)
    write_stream, write_stream_reader = anyio.create_memory_object_stream(0)
    # 定义两个并发执行的异步函数，分别用来读取标准输入和写入标准输出
    async def stdin_reader():
        try:
            async with read_stream_writer:
                async for line in stdin:
                    line = line.strip()
                    if not line:
                        continue
                    try:
                        logger.info(f"Received line: {line}")
                        message = json.loads(line) # 将 JSON 格式的字符串 解析（反序列化）为 Python 对象
                    except Exception as exc:
                        logger.error(f"JSON decode error: {exc}, line: {line}")
                        await read_stream_writer.send(exc)
                        continue
                    await read_stream_writer.send(message) # 模块间传递消息
        except anyio.ClosedResourceError:
            await anyio.lowlevel.checkpoint()

    async def stdout_writer():
        try:
            async with write_stream_reader:
                # 其他模块可以通过write_stream发送消息到这个函数
                async for message in write_stream_reader:
                    logger.info(f"Sending response to client: {message}")
                    await stdout.write(json.dumps(message) + "\n") # 将消息转换为JSON格式并写入标准输出
                    await stdout.flush() # 刷新输出缓冲区，确保消息及时输出
        except anyio.ClosedResourceError:
            await anyio.lowlevel.checkpoint()

    # 并发执行上述两个函数，确保同时处理输入和输出
    async with anyio.create_task_group() as tg:
        tg.start_soon(stdin_reader)
        tg.start_soon(stdout_writer)
        yield read_stream, write_stream