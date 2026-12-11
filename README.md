# Message-Masterr

把 LINE 轉傳的文件電子檔（PDF、Excel、Word、圖片等）自動收下存檔，作為後續資料核對、審查、擷取、以範本建檔與修正的入口。

## 目前功能：LINE Bot 收檔入口

- 接收 LINE Messaging API 的 webhook（`POST /callback`），先驗證 `X-Line-Signature` 簽章，簽章不符回 400。
- 使用者傳給 Bot 的「檔案」與「照片」訊息，會從 LINE 下載內容後存成：
  `<STORAGE_DIR>/<台北時間日期>/<類別>/<訊息ID>_<原檔名>`
  類別依副檔名分為 `pdf`、`excel`、`word`、`image`、`archive`、`other`。
- 存檔後回覆一則確認訊息，例如「已收到PDF：估驗計價單.pdf」。
- 文字、貼圖、外部連結圖片等其他訊息不處理。

## 安裝與啟動

```bash
pip install -e ".[dev]"
export LINE_CHANNEL_SECRET=你的頻道密鑰
export LINE_CHANNEL_ACCESS_TOKEN=你的頻道存取權杖
export STORAGE_DIR=inbox   # 可省略，預設為 ./inbox
uvicorn message_masterr.app:create_app_from_env --factory --host 0.0.0.0 --port 8000
```

## 在 LINE Developers 設定

1. 在 [LINE Developers Console](https://developers.line.biz/console/) 建立 Messaging API 頻道。
2. 「Basic settings」取得 Channel secret；「Messaging API」頁簽發 Channel access token（long-lived）。
3. Webhook URL 填入 `https://<你的網域>/callback`，開啟「Use webhook」，按「Verify」應顯示成功。
   本機測試可用 ngrok 等工具把 8000 埠對外開放取得 https 網址。
4. 建議在 LINE Official Account Manager 關閉「自動回應訊息」，避免和 Bot 的確認訊息重複。

## 測試

```bash
pytest
```
