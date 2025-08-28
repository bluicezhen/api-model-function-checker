#!/usr/bin/env python3
"""
OpenAI API 模型功能检测工具
检测指定 API 端点上的模型是否支持 function calling (tools 参数)
"""

import argparse
import json
import sys
from typing import List, Dict, Any
import requests
import inquirer


def get_models(base_url: str, api_key: str = "EMPTY") -> List[str]:
    """获取 API 端点支持的模型列表"""
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json"
    }
    
    try:
        response = requests.get(f"{base_url}/models", headers=headers)
        response.raise_for_status()
        data = response.json()
        
        # 提取模型名称
        models = []
        if "data" in data:
            for model in data["data"]:
                models.append(model["id"])
        
        return models
    except requests.exceptions.RequestException as e:
        print(f"获取模型列表失败: {e}")
        sys.exit(1)


def check_function_calling_support(base_url: str, model: str, api_key: str = "EMPTY") -> bool:
    """检查模型是否支持 function calling"""
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json"
    }
    
    # 创建一个简单的工具定义用于测试
    tools = [
        {
            "type": "function",
            "function": {
                "name": "get_weather",
                "description": "获取指定城市的天气信息",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "city": {
                            "type": "string",
                            "description": "城市名称"
                        }
                    },
                    "required": ["city"]
                }
            }
        }
    ]
    
    payload = {
        "model": model,
        "messages": [
            {
                "role": "user",
                "content": "北京今天的天气怎么样？"
            }
        ],
        "tools": tools,
        "tool_choice": "auto"
    }
    
    try:
        response = requests.post(
            f"{base_url}/chat/completions",
            headers=headers,
            json=payload
        )
        
        if response.status_code == 200:
            # 如果请求成功，说明支持 function calling
            return True
        else:
            # 检查错误信息是否与 tools 参数相关
            error_data = response.json()
            error_msg = error_data.get("error", {}).get("message", "").lower()
            if "tools" in error_msg or "function" in error_msg:
                print(f"  ❌ 模型不支持 function calling: {error_data.get('error', {}).get('message')}")
                return False
            else:
                print(f"  ⚠️  检测时出现其他错误: {error_data.get('error', {}).get('message')}")
                return False
                
    except requests.exceptions.RequestException as e:
        print(f"  ❌ 请求失败: {e}")
        return False


def select_model_interactive(models: List[str]) -> List[str]:
    """使用交互式界面选择模型"""
    print("\n可用模型列表:")
    print("-" * 50)
    
    questions = [
        inquirer.Checkbox(
            'models',
            message="请选择要检测的模型 (使用空格键选择/取消选择，回车确认):",
            choices=models,
        ),
    ]
    
    answers = inquirer.prompt(questions)
    return answers['models'] if answers else []


def main():
    parser = argparse.ArgumentParser(description="检测 OpenAI API 模型是否支持 function calling")
    parser.add_argument("--base-url", required=True, help="API 基础 URL (例如: http://localhost:8000/v1)")
    parser.add_argument("--api-key", default="EMPTY", help="API 密钥 (可选，默认为 'EMPTY')")
    
    args = parser.parse_args()
    
    print(f"正在从 {args.base_url} 获取模型列表...")
    models = get_models(args.base_url, args.api_key)
    
    if not models:
        print("未找到任何模型")
        sys.exit(1)
    
    print(f"找到 {len(models)} 个模型")
    
    # 让用户选择要检测的模型
    selected_models = select_model_interactive(models)
    
    if not selected_models:
        print("未选择任何模型")
        sys.exit(0)
    
    print(f"\n开始检测 {len(selected_models)} 个模型的 function calling 支持情况...")
    print("=" * 60)
    
    results = []
    for model in selected_models:
        print(f"\n检测模型: {model}")
        supports = check_function_calling_support(args.base_url, model, args.api_key)
        
        if supports:
            print(f"  ✅ 支持 function calling")
        
        results.append({
            "model": model,
            "supports_function_calling": supports
        })
    
    # 输出总结
    print("\n" + "=" * 60)
    print("检测完成！结果总结:")
    print("=" * 60)
    
    supported_count = sum(1 for r in results if r["supports_function_calling"])
    print(f"总共检测了 {len(results)} 个模型")
    print(f"支持 function calling 的模型: {supported_count}")
    print(f"不支持 function calling 的模型: {len(results) - supported_count}")
    
    # 输出详细信息
    print("\n详细信息:")
    for result in results:
        status = "✅ 支持" if result["supports_function_calling"] else "❌ 不支持"
        print(f"  {result['model']}: {status}")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n程序被用户中断")
        sys.exit(0)