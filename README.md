# Cozy Literary Style Image Agent (文青舒適風統一圖像產生 Agent)

本專案為 115-1 TAICA《生成式 AI：文字與圖像生成的原理與實務》作業專案。
採用**「雙模式架構（Dual-Mode Architecture）」**：
1. **API 自動化模式（需設定付費 / 開通圖像額度之 `GEMINI_API_KEY`）**：供具備 API 金鑰的使用者或助教直接透過指令列一鍵生成統一風格圖像。
2. **免費網頁版工作流模式（`--prompt-only` 零付費方案）**：若無付費 API Key 或免費額度為 0，可執行 `--prompt-only` 匯出完整組合後的風格指令，直接貼入免費版 Gemini 網頁介面或 Google AI Studio 網頁對話框生成圖像，並將成品存於 `outputs/`。

## 專案架構

```text
cozy-style-agent/
├── README.md                  # 專案說明、雙模式操作指南與一致風格驗證說明
├── .env.example               # API Key 環境變數範本（不將真實私鑰上傳至 GitHub）
├── .gitignore                 # 忽略 .env 與 Python 暫存檔，保留 outputs/ 範例作品
├── requirements.txt           # Python 套件相依清單
├── app.py                     # 主程式：支援 API 直接生圖與 --prompt-only 網頁提示詞匯出
├── outputs/                   # 放置生成完成的統一風格作品（poster / card / cover）
│   └── .gitkeep
└── prompts/
    ├── style_bible.txt        # 核心「文青舒適風」System Instructions 風格規範
    └── templates.json         # 不同用途（海報 3:4、學習圖卡 1:1、封面 16:9）的模板設定
```

## 快速開始

### 模式 A：使用 API Key 直接生成（適合有開通生圖額度之 API Key 使用者）
```bash
pip install -r requirements.txt
cp .env.example .env
# 編輯 .env 填入已開通圖像生成額度的 GEMINI_API_KEY

python app.py --type poster --topic "週末午後的慢讀時光"
python app.py --type card --topic "Self-Attention 自注意力機制重點筆記"
python app.py --type cover --topic "生成式 AI 多模態創作工作流"
```

### 模式 B：零付費網頁 AI 生成工作流（適合無付費 Key 之學生／免費使用者）
```bash
# 1. 執行指令匯出完整 Style Bible + 用途模板組合提示詞（不消耗任何 API 額度）
python app.py --type poster --topic "週末午後的慢讀時光" --prompt-only
python app.py --type card --topic "Self-Attention 自注意力機制重點筆記" --prompt-only
python app.py --type cover --topic "生成式 AI 多模態創作工作流" --prompt-only

# 2. 將終端機輸出的完整 Prompt 貼入免費版 Gemini 網頁介面生成圖片
# 3. 將下載的圖片依序命名為 poster_output.png、card_output.png、cover_output.png 放入 outputs/
```
