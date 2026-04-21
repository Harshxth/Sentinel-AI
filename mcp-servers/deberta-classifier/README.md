# `sentinel-deberta` — MCP Server

Exposes the Sentinel AI fine-tuned DeBERTa-v3 stress classifier as a [Model Context Protocol](https://modelcontextprotocol.io) server. Any MCP-compatible client (Claude Desktop, Cursor, Zed, custom apps) can call the classifier as a tool.

## Tools exposed

| Tool | Description | Latency |
|---|---|---|
| `classify_stress(text)` | Fine-tuned DeBERTa prediction — label + confidence | ~200 ms |
| `classify_with_reasoning(text)` | Full multi-agent pipeline — Screener → (Adversarial if uncertain) → Judge | 200 ms – 3 s |
| `model_info()` | Server metadata and checkpoint status | instant |

## Prerequisites

- Trained DeBERTa checkpoint at `../../models/deberta_finetuned/` (run notebook 03 first)
- `pip install -r ../../requirements.txt`

## Claude Desktop integration

Add this to your Claude Desktop MCP config (`%APPDATA%\Claude\claude_desktop_config.json` on Windows, `~/Library/Application Support/Claude/claude_desktop_config.json` on macOS):

```json
{
  "mcpServers": {
    "sentinel-deberta": {
      "command": "python",
      "args": [
        "C:\\Users\\hanst\\Sentinal - Ai\\mcp-servers\\deberta-classifier\\server.py"
      ]
    }
  }
}
```

Restart Claude Desktop. You should now be able to ask Claude:

> "Is this Reddit post stressed? *I can't sleep, everything feels pointless, and I don't know what to do.*"

And Claude will call `classify_stress` automatically.

## Test locally (without Claude Desktop)

```bash
# From project root
python mcp-servers/deberta-classifier/server.py
```

The server speaks MCP over stdio. To verify it starts correctly, it will block waiting for requests — kill it with Ctrl+C.

## Why build this?

- **Interoperability.** The Screener agent inside Sentinel AI can now be consumed by the entire MCP ecosystem. Other researchers can plug it into their own agentic workflows without importing Python code.
- **Portfolio value.** MCP is the emerging 2025/26 standard for tool use across Claude-compatible clients. This demonstrates fluency with the ecosystem.
- **Dogfooding.** During the classroom demo, the presenter can switch to Claude Desktop mid-talk and interact with the model conversationally — a more memorable presentation than a fixed Streamlit UI.
