#!/usr/bin/env python3
"""
毎日定時にYouTube動画を自動アップロードするスケジューラー

使い方:
  python scheduler.py              # queue.yaml を読み込んでスケジュール実行
  python scheduler.py --now        # 今すぐキュー先頭の動画をアップロード
  python scheduler.py --list       # キュー一覧を表示
"""

import argparse
import json
import logging
import sys
import time
from datetime import datetime
from pathlib import Path

import schedule
import yaml

from youtube_uploader import upload_video

LOG_FORMAT = "%(asctime)s [%(levelname)s] %(message)s"
logging.basicConfig(level=logging.INFO, format=LOG_FORMAT)
log = logging.getLogger(__name__)

QUEUE_FILE = "queue.yaml"
HISTORY_FILE = "upload_history.json"


def load_queue() -> list[dict]:
    if not Path(QUEUE_FILE).exists():
        log.error(f"{QUEUE_FILE} が見つかりません。queue.yaml.example を参考に作成してください。")
        sys.exit(1)

    with open(QUEUE_FILE, encoding="utf-8") as f:
        data = yaml.safe_load(f)

    return data.get("videos", [])


def save_queue(videos: list[dict]) -> None:
    with open(QUEUE_FILE, "w", encoding="utf-8") as f:
        yaml.dump({"videos": videos}, f, allow_unicode=True, default_flow_style=False)


def load_history() -> list[dict]:
    if not Path(HISTORY_FILE).exists():
        return []
    with open(HISTORY_FILE, encoding="utf-8") as f:
        return json.load(f)


def save_history(history: list[dict]) -> None:
    with open(HISTORY_FILE, "w", encoding="utf-8") as f:
        json.dump(history, f, ensure_ascii=False, indent=2)


def run_next_upload() -> None:
    videos = load_queue()

    pending = [v for v in videos if not v.get("uploaded")]
    if not pending:
        log.info("キューに未アップロードの動画がありません。")
        return

    video = pending[0]
    log.info(f"キュー先頭の動画をアップロードします: {video.get('title')}")

    try:
        response = upload_video(
            file_path=video["file"],
            title=video["title"],
            description=video.get("description", ""),
            tags=video.get("tags", []),
            category_id=str(video.get("category_id", "22")),
            privacy=video.get("privacy", "private"),
            made_for_kids=video.get("made_for_kids", False),
        )

        # 履歴に保存
        history = load_history()
        history.append({
            "video_id": response.get("id"),
            "title": video["title"],
            "file": video["file"],
            "uploaded_at": datetime.now().isoformat(),
            "privacy": video.get("privacy", "private"),
        })
        save_history(history)

        # キューにアップロード済みフラグを立てる
        for v in videos:
            if v.get("file") == video["file"] and v.get("title") == video["title"]:
                v["uploaded"] = True
                v["uploaded_at"] = datetime.now().isoformat()
                v["video_id"] = response.get("id")
                break
        save_queue(videos)

        log.info(f"完了: https://www.youtube.com/watch?v={response.get('id')}")

    except FileNotFoundError as e:
        log.error(str(e))
    except Exception as e:
        log.error(f"アップロード中にエラーが発生しました: {e}")
        raise


def list_queue() -> None:
    videos = load_queue()
    if not videos:
        print("キューは空です。")
        return

    print(f"\n{'#':<4} {'タイトル':<30} {'ファイル':<30} {'状態':<10} {'時刻'}")
    print("-" * 90)
    for i, v in enumerate(videos, 1):
        status = "✅ 完了" if v.get("uploaded") else "⏳ 待機"
        uploaded_at = v.get("uploaded_at", "-")
        print(f"{i:<4} {v.get('title',''):<30} {v.get('file',''):<30} {status:<10} {uploaded_at}")
    print()


def start_scheduler(upload_time: str) -> None:
    log.info(f"スケジューラー起動。毎日 {upload_time} にアップロードします。")
    log.info("終了するには Ctrl+C を押してください。")

    schedule.every().day.at(upload_time).do(run_next_upload)

    # 次回実行時刻を表示
    next_run = schedule.next_run()
    log.info(f"次回アップロード予定: {next_run}")

    while True:
        schedule.run_pending()
        time.sleep(30)


def main():
    parser = argparse.ArgumentParser(description="YouTube 自動アップロードスケジューラー")
    parser.add_argument("--now", action="store_true", help="今すぐキュー先頭の動画をアップロード")
    parser.add_argument("--list", action="store_true", help="キュー一覧を表示")
    parser.add_argument(
        "--time",
        default="09:00",
        metavar="HH:MM",
        help="毎日のアップロード時刻 (デフォルト: 09:00)",
    )
    args = parser.parse_args()

    if args.list:
        list_queue()
        return

    if args.now:
        run_next_upload()
        return

    start_scheduler(args.time)


if __name__ == "__main__":
    main()
