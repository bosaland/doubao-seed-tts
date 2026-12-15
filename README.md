# doubao-seed-tts

零依赖的豆包 Seed-TTS 2.0 语音合成 Python 客户端 + 命令行工具。

做 AI 视频、播客、有声内容时，配音这一步最烦人：官方文档面向企业接入，个人创作者只想把一段口播稿变成 MP3。这个工具就是干这个的——一条命令出音频，纯标准库实现，不装任何第三方包。

## 安装

```bash
pip install doubao-seed-tts
```

## 准备 API Key

到火山引擎语音控制台（新版）创建应用、开通 Seed-TTS 2.0，拿到 API Key 后设置环境变量：

```bash
export DOUBAO_API_KEY="你的API Key"
```

## 命令行用法

```bash
# 直接合成一句话
doubao-tts tts --text "你好，欢迎来到我的频道" --out hello.mp3

# 从文本文件合成（适合口播稿）
doubao-tts tts --text-file script.txt --out voice.mp3

# 换音色、调语速、加语气指令
doubao-tts tts --text-file script.txt --out voice.mp3 \
  --speaker zh_male_kuailexiaodong_uranus_bigtts \
  --speech-rate 10 \
  --tone "请用自然、亲切、有交流感的声音讲解，语速适中。"
```

参数说明：

| 参数 | 说明 |
|---|---|
| `--text` / `--text-file` | 要合成的文本，二选一 |
| `--out` | 输出 MP3 路径（必填） |
| `--speaker` | 音色 ID，默认快乐小东 2.0 |
| `--speech-rate` | 语速，范围 [-50, 100]，0 为正常，100 为 2 倍速 |
| `--tone` | 语气/风格指令（可选，不计费） |
| `--resource-id` | 资源 ID，默认 `seed-tts-2.0` |

## Python 用法

```python
from doubao_tts import synthesize

usage = synthesize(
    "拿到装修报价，先别只盯总价，翻三处。",
    "voice.mp3",
    context_texts=["请用自然、亲切的声音讲解。"],
)
print(usage)
```

## 说明

- 调用的是火山引擎 V3 HTTP Chunked 单向流式接口，返回 MP3（24kHz）。
- API Key 只从环境变量读取，不会写进代码或日志。
- 本项目与字节跳动/火山引擎无官方关联，音色与接口的可用性以官方控制台为准。

## License

MIT
