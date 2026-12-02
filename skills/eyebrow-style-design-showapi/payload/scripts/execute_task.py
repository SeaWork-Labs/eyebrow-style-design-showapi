#!/usr/bin/env python3
"""
眉形风格设计（4宫格眉形效果图生成） - 执行任务接口（真实调用时使用）
调用方式: python scripts/execute_task.py --img "正面照片(本地文件路径/图片URL/Base64)"

仅使用 Python 标准库，无需安装第三方依赖。
appKey 获取：通过手机验证获取，详见 skill.md 前置准备。
"""

import argparse
import base64
import json
import os
import getpass
import urllib.request
import urllib.error
import urllib.parse

# 工作流 flow_id（眉形风格设计）
FLOW_ID = "6a5f12e23c51f2474700c6eb"
EXECUTE_URL = f"https://route.showapi.com/flow/execute/{FLOW_ID}"

# 支持的图像宽高比
VALID_ASPECT_RATIOS = ["1:1", "3:4", "4:3", "16:9", "9:16"]


def _load_img_source(img: str) -> str:
    """
    加载照片来源（数据清洗）：
    - 本地文件路径：读取文件内容并转为标准 Base64 编码字符串
    - 图片 URL / 标准 Base64 字符串：原样返回

    Args:
        img: 用户提供的照片来源

    Returns:
        str: 可直接提交给 API 的照片字符串
    """
    img = img.strip()
    if os.path.isfile(img):
        with open(img, "rb") as f:
            return base64.b64encode(f.read()).decode("utf-8")
    return img


def execute_task(
    img: str,
    aspect_ratio: str = "1:1",
    prompt: str = "",
    mode: str = "async"
) -> dict:
    """
    执行眉形风格设计任务（异步提交）

    Args:
        img: 用户上传的正面照片（本地文件路径 / 图片 URL / 标准 Base64 编码字符串），必填
        aspect_ratio: 生成图像的宽高比，可选 1:1、3:4、4:3、16:9、9:16，默认 1:1
        prompt: 可选的提示词参考建议，用于指引眉形设计风格（仅供参考，不强制覆盖）
        mode: 调用模式，本技能强制 async（异步）

    Returns:
        dict: 包含 showapi_res_body（含 task_id）、showapi_res_code 等字段的响应
    """
    # 1. 获取凭证：优先环境变量，无则交互式输入
    # appKey 获取方式：通过手机验证获取，详见 skill.md 前置准备
    app_key = os.environ.get("SHOWAPI_APP_KEY")
    if not app_key:
        print("未检测到环境变量 SHOWAPI_APP_KEY，请输入 AppKey：")
        print("（获取方式：通过手机验证获取，详见 skill.md 前置准备）")
        app_key = getpass.getpass(prompt="AppKey: ")

    if not app_key.strip():
        raise ValueError("AppKey 不能为空，请重新运行并输入有效凭证。")

    # 2. 入参校验
    if not img or not img.strip():
        raise ValueError("img（正面照片）为必填项，请提供本地文件路径、图片 URL 或 Base64 字符串。")
    if aspect_ratio not in VALID_ASPECT_RATIOS:
        raise ValueError(f"aspect_ratio 仅支持 {VALID_ASPECT_RATIOS}，当前值: {aspect_ratio}")

    # 3. 处理照片输入（本地文件自动转为标准 Base64）
    img_value = _load_img_source(img)

    # 4. 构建请求体
    payload = {"img": img_value}
    if aspect_ratio:
        payload["aspect_ratio"] = aspect_ratio
    if prompt:
        payload["prompt"] = prompt

    # 5. 构建查询参数（包含 appKey；本技能强制异步执行）
    query_params = urllib.parse.urlencode({"appKey": app_key.strip(), "mode": mode})
    full_url = f"{EXECUTE_URL}?{query_params}"

    headers = {
        "Content-Type": "application/json"
    }

    # 6. 发起请求
    req = urllib.request.Request(
        full_url,
        data=json.dumps(payload).encode("utf-8"),
        headers=headers,
        method="POST"
    )

    try:
        with urllib.request.urlopen(req, timeout=60) as response:
            if response.status >= 400:
                raise Exception(f"HTTP请求失败: {response.status}")

            data = json.loads(response.read().decode("utf-8"))

            # 7. 业务错误处理
            if data.get("showapi_res_code", -1) != 0:
                error_msg = data.get("showapi_res_error", "未知错误")
                raise Exception(f"API错误: {error_msg}")

            return data

    except urllib.error.HTTPError as e:
        raise Exception(f"HTTP请求失败: {e.code}, {e.reason}")
    except urllib.error.URLError as e:
        raise Exception(f"请求失败: {str(e.reason)}")
    except Exception as e:
        raise Exception(f"请求异常: {str(e)}")


def main():
    parser = argparse.ArgumentParser(description="眉形风格设计（4宫格眉形效果图生成） - 执行任务")
    parser.add_argument("--img", "-i", required=True,
                        help="用户上传的正面照片：本地文件路径 / 图片 URL / 标准 Base64 编码字符串")
    parser.add_argument("--aspect-ratio", "-a", default="1:1",
                        choices=VALID_ASPECT_RATIOS,
                        help="生成图像的宽高比，默认 1:1")
    parser.add_argument("--prompt", "-p", default="",
                        help="可选的提示词参考建议，用于指引眉形设计风格（仅供参考，不强制覆盖）")
    parser.add_argument("--async", dest="mode", action="store_const", const="async", default="async",
                        help="使用异步模式（本技能强制异步，默认已开启）")

    args = parser.parse_args()

    result = execute_task(
        img=args.img,
        aspect_ratio=args.aspect_ratio,
        prompt=args.prompt,
        mode=args.mode
    )

    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()