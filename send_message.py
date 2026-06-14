import os
from dotenv import load_dotenv
from linebot.v3.messaging import (
    Configuration,
    ApiClient,
    MessagingApi,
    PushMessageRequest,
    TextMessage,
)

# ───────────────────────────────────────────
# 1. .env ファイルから環境変数を読み込む
# ───────────────────────────────────────────
load_dotenv()

CHANNEL_ACCESS_TOKEN = os.getenv("LINE_CHANNEL_ACCESS_TOKEN")
USER_ID              = os.getenv("LINE_USER_ID")

# ───────────────────────────────────────────
# 2. LINE API クライアントを初期化する
# ───────────────────────────────────────────
configuration = Configuration(access_token=CHANNEL_ACCESS_TOKEN)

# ───────────────────────────────────────────
# 3. メッセージを送信する関数
# ───────────────────────────────────────────
def send_line_message(user_id: str, message: str) -> None:
    """
    指定したユーザーにLINEメッセージを送信する

    Args:
        user_id : 送信先のLINEユーザーID
        message : 送信するテキストメッセージ
    """
    with ApiClient(configuration) as api_client:
        line_bot_api = MessagingApi(api_client)

        request = PushMessageRequest(
            to=user_id,
            messages=[TextMessage(type="text", text=message)],
        )

        response = line_bot_api.push_message(push_message_request=request)
        print("✅ 送信成功！")


# ───────────────────────────────────────────
# 4. 実行
# ───────────────────────────────────────────
if __name__ == "__main__":
    send_line_message(
        user_id=USER_ID,
        message="こんにちは！LINE Messaging API からの自動送信テストです🎉",
    )