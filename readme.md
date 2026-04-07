# 这是一个MCP学习项目

Anthropic还提供了一整套MCP客户端、服务端SDK等各种开发工具，并且支持Python， TypeScript和Java等多种语言，借助SDK, 仅需几行代码就可以快速开发一个MCP服务器了。

MCP开发要求借助uv进行虚拟环境创建和依赖管理，uv是一个Python依赖管理工具（类似于anaconda, 但更轻量级）。
## 安装uv
```
pip install uv
```

## 创建项目
```
uv init 1-mcp-demo

cd 1-mcp-demo
```

## 创建虚拟环境
```
uv venv
```

## 激活虚拟环境
.venv\Scripts\activate #windows下激活虚拟环境的方式

source .venv/bin/activate # linux下激活虚拟环境的方式

## 运行项目
```
python client.py server.py
```


## my-io-server
参考源码实现一个简易版mcp io server