# 摂津サウナ（NEXT SETTSU ALLIANCE）進捗ページ

NSAメンバー向けの内部進捗ページ。全ページ `noindex`、URLを知っている人だけが見られる。

公開URL: https://yamadagenki0526icloudcom-hash.github.io/settsu-tasks-status/

## 構成

| パス | 内容 |
| --- | --- |
| `docs/index.html` | ダッシュボード本体（進み具合のグラフ、項目ごとの状況、担当、次回定例、未決事項） |
| `docs/data.json` | 表示するデータ。ここだけ書き換えればページが変わる |

## 更新のしかた

データの正本は **Notionの「NEXT SETTSU ALLIANCE｜進捗・計画共有」ページ**。
ミーティング後にNotion側を更新したうえで、Claude Codeに

> 摂津サウナの状況ページをNotionの内容で更新して

と頼めば、`docs/data.json` を書き換えて push まで行う。

手で直す場合は `docs/data.json` を編集して push すれば、1〜2分でGitHub Pagesに反映される。

## 載せないもの

チームが読んで意味のある情報だけを載せる。以下は書かない。

- URL、ファイルパス、コミットハッシュなどの技術的な情報
- AIエージェント向けの作業メモ

## 配色

進み具合の3段階は同系statusの順序スケール（完了→進行中→これから）。
色覚多様性を含めた判別性を検証済み（通常視 ΔE 20.9 / CVD 17.5、ダークは 17.4 / 14.5）。
色だけで意味を伝えないよう、すべてのラベルに文字を併記している。
