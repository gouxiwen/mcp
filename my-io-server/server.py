# 仿mcp sdk stdio类型的server实现
from asyncio.log import logger

import anyio
from stdio import stdio_server
from tools import add


class IOServer:
    async def runIO(self, read_stream: anyio.abc.ObjectReceiveStream[str | Exception], write_stream: anyio.abc.ObjectSendStream[str]) -> None:
        # 接收客户端的消息
        async for message in read_stream:
            if message["method"] == "add":
                result = add(message["args"])
                await write_stream.send({"type": "result", "result": result})
                continue
            # 发送响应给客户端
            await write_stream.send(
                {"status": "success", "message": "Message received"}
            )

    async def run_stdio_async(self) -> None:
        logger.info("Starting stdio server...")
        async with stdio_server() as (read_stream, write_stream):
            await self.runIO(read_stream, write_stream)
           
    def run(self):
        anyio.run(self.run_stdio_async)
