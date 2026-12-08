# シネマ原稿アプリ（くれよん一宮の読み物「映画館が選ぶ 今月の1本。」）

> 🔴 作業の前に必ず（2026-11-09 YOU）：どんな指示でも、**作業を始める前に**、手順書・README・notes の記録・experience を探して読んでからやる（聞く前ではなく、作業する前）。記録に答えがあることはYOUに聞かない。

シネマ担当者が入力 → PDFでお客さん（映画館）に確認 → 直しは原稿データ(.zip)を戻して続きから →
OKならPDFと原稿データを高橋さんへメール → 高橋さんの手元でイラレに組み上げ（engineering/cinema/）。
YOUの依頼・決まり：secretary/notes/2026-10-28-decisions.md（シネマの節）。アタ原アプリとは別のアプリ。

## ファイル
| ファイル | 役割 |
|---|---|
| streamlit_app.py | 画面 |
| cinema_core.py | PDFを組む（背景＋座標＋決まり） |
| cinema_io.py | docx/xlsxの読み込み・表記のそろえ・原稿データzip |
| template/background_app.pdf | 背景（ベースから変わる所を消したもの・軽くした版） |
| template/layout.json | 置く場所の座標（mm） |
| tools/extract_layout.jsx | ベースが変わったら、これで座標と背景を作り直す |

## 手元で動かす
```
CINEMA_APP_DEV=1 .venv/bin/python -m streamlit run streamlit_app.py --server.port 8531
```

## ベースが変わったとき
1. 新しい シネマ.ai を template/シネマ_base.ai にコピー
2. tools/extract_layout.jsx をイラレで流す → layout_raw.json（→ layout.json にコピー）
3. 開いたままの書類を「[高品質印刷]」でPDF保存 → 軽くして background_app.pdf（notes 10/28 の手順）

## 作品名チェック（試作・2026-12-08 YOU「虎に翼の劇場版・アイカツの～に気がつける仕組みをアプリで」）
- `title_check.py` の `check_titles(作品名の一覧)`：映画.com の作品ページと、その「オフィシャルサイト」の題を読んでくらべる（AIなし・お金なし・25作品で約25秒）
  - ① 字のちがい（スペース・記号は外してくらべる）＝「劇場版」の付け忘れ など
  - ② 年齢制限 R15+・R18+ が映画.com にあるのに原稿に無い／ちがう（🔴 12/08 YOU「PGは指摘なくてOK・Rだけ」＝PG12 は知らせない）
  - ③ 公式サイトの題と、区切りの記号（～／：「」）がちがう
- 2701 で試した結果：虎に翼・40までにしたい10のこと（劇場版）／アイカツ（～）／アンダーストレージ（／）／PG12・R15+ 5本 をペアチェックの指摘と同じく出せた。ミスの出し過ぎ＝フュリアス（映画.com のルビ）・ミッション：インポッシブル（別の作品のページ）・映画.com に無い3本
- ⏳ まだアプリの画面にはつないでいない（YOU の OK のあと）。前の「AIで照合」（cinema_ai.verify_movie）は4作品だけ・スペースを見ない
