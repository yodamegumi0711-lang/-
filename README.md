# YouTube 自動アップロードスケジューラー

毎日指定した時刻に動画を YouTube へ自動アップロードするツールです。

---

## セットアップ手順

### 1. YouTube Data API の認証情報を取得する

1. [Google Cloud Console](https://console.cloud.google.com/) にアクセス
2. 新しいプロジェクトを作成（または既存のプロジェクトを選択）
3. **「APIとサービス」→「ライブラリ」** から `YouTube Data API v3` を有効化
4. **「APIとサービス」→「認証情報」** から **OAuth 2.0 クライアントID** を作成
   - アプリケーションの種類: **デスクトップアプリ**
5. 作成された認証情報をダウンロードし、`client_secrets.json` という名前でこのフォルダに置く

### 2. Python 環境を準備する

```bash
python -m venv venv
source venv/bin/activate   # Windows の場合: venv\Scripts\activate
pip install -r requirements.txt
```

### 3. 設定ファイルをコピーする

```bash
cp queue.yaml.example queue.yaml
cp .env.example .env
```

### 4. `queue.yaml` を編集する

`uploads/` フォルダに動画ファイルを入れ、`queue.yaml` にタイトル・説明・タグを記入します。

```yaml
videos:
  - title: "動画タイトル"
    file: "uploads/myvideo.mp4"
    description: "動画の説明"
    tags:
      - vlog
    privacy: private   # private / unlisted / public
```

---

## 使い方

### 毎日 09:00 に自動アップロード（デフォルト）

```bash
python scheduler.py
```

### 毎日 18:30 に自動アップロード

```bash
python scheduler.py --time 18:30
```

### 今すぐキュー先頭の動画をアップロード

```bash
python scheduler.py --now
```

### キューの一覧を確認

```bash
python scheduler.py --list
```

---

## 動作の流れ

1. `queue.yaml` の `videos` リストを上から順に処理します
2. `uploaded: true` がついていない動画を1本アップロードします
3. アップロード完了後、`queue.yaml` に `uploaded: true` と動画IDが記録されます
4. `upload_history.json` にも履歴が保存されます
5. 翌日の定刻に次の動画がアップロードされます

---

## ファイル構成

```
.
├── scheduler.py          # メインスクリプト
├── youtube_uploader.py   # YouTube API アップロードモジュール
├── queue.yaml            # アップロード待ち動画リスト（自分で作成）
├── queue.yaml.example    # サンプル設定ファイル
├── requirements.txt      # Python 依存ライブラリ
├── .env                  # 環境変数（自分で作成）
├── .env.example          # 環境変数のサンプル
├── client_secrets.json   # Google OAuth 認証情報（自分で配置）
├── token.json            # 自動生成されるアクセストークン
├── upload_history.json   # アップロード履歴（自動生成）
└── uploads/              # 動画ファイルを入れるフォルダ
```

---

## 注意事項

- **`client_secrets.json` と `token.json` は絶対に Git にコミットしないでください**（.gitignore 設定済み）
- 初回実行時にブラウザが開き、Google アカウントでの認証が求められます
- YouTube Data API には1日あたりのアップロード上限（クォータ）があります
- PCをスリープ・シャットダウンしているとスケジュールが実行されません。常時起動が必要な場合はクラウドサーバーの利用を検討してください
