# Intensive Reader · 英文原著精读

![Intensive Reader](assets/hero.zh-CN.svg)

**把你自己的任意一本英文原著，变成带精读标注的 EPUB。**
免费开源。没有书单限制，没有付费墙，不用注册。

长句用红斜杠切块。每句三层折叠：原文、逐块翻译、语境/文化/句型讲解。
每段结尾有无标记重读：同一段原文再读一遍，不带任何标注，读完一段是真的读进去了。

## 怎么用

1. **你提供书。** 你自己拥有的书，拿出一章纯文本。
2. **AI agent 按 [SKILL.md](SKILL.md) 标注**：切块、翻译、讲解、考试词汇标签
   （四六级、雅思、托福、考研等）。任何能读 skill 文件、能跑 Python 的 agent 都行。
3. **构建器生成 EPUB**（纯标准库 Python，零依赖）：

```bash
python3 src/build_epub.py book.json -o book.epub
```

在 Apple Books、Kindle、微信读书等标准阅读器里打开。折叠用原生
`<details>`，离线可用，不需要 JavaScript。

切块器给 agent 一个初版切分：

```bash
python3 src/chunker.py "It is a truth universally acknowledged, that a single man in possession of a good fortune, must be in want of a wife."
```

## 难度三档

| 档位 | 适合 | 标注密度 |
|---|---|---|
| `starter` | 初高中 | 每块都译，大部分实词有注 |
| `fluent` | 四六级、上班族 | 每块都译，只注卡点 |
| `advanced` | 文学阅读 | 只译难块，注风格和典故 |

## 示例

`examples/pride-and-prejudice-ch1.json` 是标注好的示例（公版文本），
`examples/pride-and-prejudice-ch1.epub` 是生成结果。重新生成：

```bash
python3 src/build_epub.py examples/pride-and-prejudice-ch1.json -o examples/pride-and-prejudice-ch1.epub
```

## 测试

```bash
python3 -m unittest discover tests
```

## 版权

处理你自己拥有的书，供自己学习。不要发布或分享受版权保护作品的标注版。
公版文本可以分享。

## 许可

MIT，见 [LICENSE](LICENSE)。

[English README](README.md)
