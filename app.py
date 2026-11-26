import argparse
from io import BytesIO
import json
import os
from pathlib import Path
from dotenv import load_dotenv
from google import genai
from google.genai import types
from PIL import Image

load_dotenv()


def load_style_bible(path: str = "prompts/style_bible.txt") -> str:
    return Path(path).read_text(encoding="utf-8")


def load_templates(path: str = "prompts/templates.json") -> dict:
    return json.loads(Path(path).read_text(encoding="utf-8"))


def build_full_prompt(work_type: str, topic: str) -> tuple[dict, str]:
    style_bible = load_style_bible()
    templates = load_templates()

    if work_type not in templates:
        raise ValueError(f"不支援的類型：{work_type}，請選擇 {list(templates.keys())}")

    template_info = templates[work_type]
    aspect_ratio = template_info["aspect_ratio"]
    user_prompt = template_info["prompt_template"].format(topic=topic)

    full_prompt = (
        f"{style_bible}\n\n"
        f"【本次生成任務】\n"
        f"用途：{template_info['name']}\n"
        f"畫面比例：{aspect_ratio}（請務必以 {aspect_ratio} 比例構圖與出圖）\n"
        f"具體畫面描述：{user_prompt}"
    )
    return template_info, full_prompt


def generate_with_api(work_type: str, topic: str, model_name: str, output_dir: str = "outputs") -> str:
    api_key = os.getenv("GEMINI_API_KEY", "").strip()
    if not api_key or api_key == "your_paid_or_image_enabled_gemini_api_key_here":
        raise ValueError(
            "找不到有效的 GEMINI_API_KEY！\n"
            "1. 若要使用 API 直接生圖：請複製 .env.example 為 .env，並填入具備生圖配額的 API Key。\n"
            "2. 若要使用免費網頁版 AI 生成：請加上 `--prompt-only` 參數匯出完整提示詞。"
        )

    template_info, full_prompt = build_full_prompt(work_type, topic)
    aspect_ratio = template_info["aspect_ratio"]

    client = genai.Client(api_key=api_key)
    print(f"正在呼叫 API（模型：{model_name}）生成 [{template_info['name']}]（比例 {aspect_ratio}），主題：{topic} ...")

    response = client.models.generate_content(
        model=model_name,
        contents=full_prompt,
        config=types.GenerateContentConfig(
            response_modalities=["IMAGE"],
        ),
    )

    os.makedirs(output_dir, exist_ok=True)
    output_path = os.path.join(output_dir, f"{work_type}_output.png")

    for part in response.parts:
        if part.inline_data and part.inline_data.data:
            image = Image.open(BytesIO(part.inline_data.data))
            image.save(output_path)
            print(f"生成完成！已儲存至：{output_path}")
            return output_path

    raise RuntimeError("未收到模型回傳的圖像資料，請確認 API Key 的生圖配額或模型設定。")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="文青舒適風統一圖像產生 Agent（支援 API 與免費網頁雙模式）")
    parser.add_argument(
        "--type",
        choices=["poster", "card", "cover"],
        default="poster",
        help="輸出用途：poster (海報 3:4) / card (學習圖卡 1:1) / cover (封面 16:9)",
    )
    parser.add_argument(
        "--topic",
        type=str,
        default="週末午後的慢讀時光",
        help="圖像主題描述",
    )
    parser.add_argument(
        "--model",
        type=str,
        default="gemini-2.5-flash-image",
        help="API 模式使用的生圖模型名稱（預設：gemini-2.5-flash-image）",
    )
    parser.add_argument(
        "--prompt-only",
        action="store_true",
        help="不呼叫 API，直接匯出完整風格規範與用途提示詞，供貼入免費網頁版 AI 生成",
    )
    args = parser.parse_args()

    if args.prompt_only:
        info, compiled_prompt = build_full_prompt(args.type, args.topic)
        print("=" * 60)
        print(f"【免費網頁版 AI 生成模式】用途：{info['name']}（比例：{info['aspect_ratio']}）")
        print("請將以下完整內容複製貼到免費版 Gemini 網頁對話框中生成圖片：")
        print("=" * 60)
        print(compiled_prompt)
        print("=" * 60)
    else:
        generate_with_api(args.type, args.topic, args.model)
