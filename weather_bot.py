import os
import requests
import schedule
import time
from dotenv import load_dotenv

# ── 既存のLINE送信関数をインポート ──
from linebot.v3.messaging import (
    Configuration, ApiClient, MessagingApi,
    PushMessageRequest, TextMessage,
)

load_dotenv()

CHANNEL_ACCESS_TOKEN = os.getenv("LINE_CHANNEL_ACCESS_TOKEN")
USER_ID              = os.getenv("LINE_USER_ID")
WEATHER_API_KEY      = os.getenv("WEATHER_API_KEY")
CITY                 = os.getenv("WEATHER_CITY", "Tokyo")

configuration = Configuration(access_token=CHANNEL_ACCESS_TOKEN)


# ─────────────────────────────────────
# 1. 天気データを取得する関数
# ─────────────────────────────────────
def get_weather() -> str:
    """3日間の天気予報を取得してテキストに変換する"""

    url = "https://api.openweathermap.org/data/2.5/forecast"
    params = {
        "q":     CITY,
        "appid": WEATHER_API_KEY,
        "units": "metric",
        "lang":  "ja",
        "cnt":   24,   # ← 3時間ごと×24件＝約3日分
    }

    response = requests.get(url, params=params)
    response.raise_for_status()

    data = response.json()

    # ─────────────────────────────────────
    # 日付ごとにデータをまとめる
    # ─────────────────────────────────────
    daily = {}  # {"05/11": [...], "05/12": [...]} のような辞書を作る

    for item in data["list"]:

        # APIの時刻文字列（"2025-05-11 09:00:00"）から日付だけ取り出す
        date_str = item["dt_txt"][:10]           # → "2025-05-11"
        month_day = date_str[5:].replace("-", "/")  # → "05/11"

        if month_day not in daily:
            daily[month_day] = []  # その日のデータリストを作る

        daily[month_day].append(item)

    # ─────────────────────────────────────
    # 曜日リスト（日付から曜日を出すために使う）
    # ─────────────────────────────────────
    weekdays = ["月", "火", "水", "木", "金", "土", "日"]

    # ─────────────────────────────────────
    # メッセージを組み立てる
    # ─────────────────────────────────────
    message = f"☀️ 3日間の天気予報（{CITY}）\n"
    message += "─────────────────\n"

    for date_key, items in list(daily.items())[:3]:  # 最初の3日分だけ使う

        # 曜日を計算する
        from datetime import datetime
        now = datetime.now()
        dt = datetime(now.year, int(date_key[:2]), int(date_key[3:]))
        weekday = weekdays[dt.weekday()]

        # その日の代表データとして昼頃（12時）に近いものを使う
        # なければ最初のデータを使う
        rep = items[0]
        for item in items:
            if "12:00:00" in item["dt_txt"]:
                rep = item
                break

        weather_desc = rep["weather"][0]["description"]
        temp         = rep["main"]["temp"]
        rain_chance  = rep.get("pop", 0) * 100

        # 傘の提案
        umbrella_msg = "☂️ 傘を忘れずに！\n" if rain_chance >= 40 else ""

        message += (
            f"\n📅 {date_key}（{weekday}）\n"
            f"🌤 天気：{weather_desc}\n"
            f"🌡 気温：{temp:.1f}℃\n"
            f"🌂 降水確率：{rain_chance:.0f}%\n"
            f"{umbrella_msg}"
        )

    message += "─────────────────"
    return message


# ─────────────────────────────────────
# 2. LINEにメッセージを送信する関数
# ─────────────────────────────────────
def send_line_message(message: str) -> None:
    with ApiClient(configuration) as api_client:
        line_bot_api = MessagingApi(api_client)
        request = PushMessageRequest(
            to=USER_ID,
            messages=[TextMessage(type="text", text=message)],
        )
        line_bot_api.push_message(push_message_request=request)
        print("✅ 天気通知を送信しました！")


# ─────────────────────────────────────
# 3. 天気を取得してLINEに送る
# ─────────────────────────────────────
def notify_weather() -> None:
    try:
        message = get_weather()
        send_line_message(message)
    except Exception as e:
        print(f"❌ エラーが発生しました: {e}")


# ─────────────────────────────────────
# 4. 毎朝8時に自動実行するスケジューラー
# ─────────────────────────────────────
if __name__ == "__main__":
    print("🤖 天気通知BOT 起動中...")

    # まず即座に1回送信して動作確認
    notify_weather()

    # 毎朝8:00に送信するよう設定
    schedule.every().day.at("08:00").do(notify_weather)

    # プログラムを動かし続ける（Ctrl+Cで停止）
    while True:
        schedule.run_pending()
        time.sleep(60)  # 1分ごとにスケジュールを確認