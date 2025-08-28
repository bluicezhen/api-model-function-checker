# OpenAI 模型 Function Calling 检测工具

这是一个简单的命令行工具，用于检测 OpenAI 兼容 API 端点上的模型是否支持 function calling（tools 参数）。

## 功能特点

- 📋 自动获取 API 端点上的所有可用模型
- 🎯 交互式选择要检测的模型（使用方向键和空格键）
- 🔍 精确检测模型是否支持 function calling
- 📊 清晰的检测结果展示
- 🛡️ 完善的错误处理

## 安装依赖

```bash
pip install -r requirements.txt
```

## 使用方法

### 基本用法

```bash
python main.py --base-url http://localhost:8000/v1
```

### 带有 API 密钥

```bash
python main.py --base-url http://localhost:8000/v1 --api-key your-api-key
```

### 参数说明

- `--base-url`: API 基础 URL（必需）
  - 例如：`http://localhost:8000/v1`
  - 例如：`https://api.openai.com/v1`

- `--api-key`: API 密钥（可选）
  - 默认值为 `"EMPTY"`
  - 如果 API 不需要密钥，可以不提供此参数

## 使用流程

1. 运行脚本后，会自动从指定的 API 端点获取模型列表
2. 使用交互式界面选择要检测的模型：
   - ↑↓ 方向键：移动光标
   - 空格键：选择/取消选择模型
   - Enter：确认选择
3. 脚本会逐个检测所选模型是否支持 function calling
4. 显示详细的检测结果和总结

## 检测原理

脚本通过发送包含 `tools` 参数的聊天完成请求来检测模型是否支持 function calling：

- 如果请求成功（状态码 200），说明模型支持 function calling
- 如果返回错误信息中包含 "tools" 或 "function" 相关内容，说明模型不支持
- 其他错误会被识别为检测过程中的问题

## 示例输出

```
正在从 http://localhost:8000/v1 获取模型列表...
找到 5 个模型

可用模型列表:
--------------------------------------------------
? 请选择要检测的模型 (使用空格键选择/取消选择，回车确认): (Press <space> to select, <a> to toggle all, <i> to invert selection)
❯◯ gpt-3.5-turbo
 ◯ gpt-4
 ◯ gpt-4-turbo
 ◯ custom-model-1
 ◯ custom-model-2

开始检测 3 个模型的 function calling 支持情况...
============================================================

检测模型: gpt-3.5-turbo
  ✅ 支持 function calling

检测模型: gpt-4
  ✅ 支持 function calling

检测模型: custom-model-1
  ❌ 模型不支持 function calling: The model does not support tools

============================================================
检测完成！结果总结:
============================================================
总共检测了 3 个模型
支持 function calling 的模型: 2
不支持 function calling 的模型: 1

详细信息:
  gpt-3.5-turbo: ✅ 支持
  gpt-4: ✅ 支持
  custom-model-1: ❌ 不支持
```

## 注意事项

- 确保网络连接正常，能够访问指定的 API 端点
- 某些 API 端点可能有速率限制，请避免过于频繁的请求
- 如果检测失败，请检查 API 密钥和 URL 是否正确