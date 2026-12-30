# 小坂こよみ v67 呼吸対応

[編集原本の復元](#cmo3編集原本の復元) · [実行用モデル](runtime/koyomi-v67.model3.json) · [呼吸モーション](runtime/breathing.motion3.json) · [比較画像](breathing-check.jpg)

[実行用フォルダー](runtime/)の全6件を、テクスチャのサブフォルダーも含めて同じ構成で取得します。Cubism Viewerで `runtime/koyomi-v67.model3.json` を開きます。

v66に `ParamBreath`（0〜1、既定値0）を追加した。吸気でカーディガンの胴がわずかに持ち上がる。実行用モデルを読み込み、`Breathing` グループの1本目を再生するか、`ParamBreath` をアプリから駆動する。同梱モーションは4秒周期。自動再生や他のモーションとの同時再生は再生アプリ側の設定・実装に従う。

Cubism Coreで正面・右45度・中間向き・右80度、および閉眼・開口・首の傾きの組み合わせを確認した。呼吸0では全メッシュの頂点がv66と一致し、呼吸で変わるのは胴のメッシュのみ（高さ方向に最大8.234ピクセル、原画座標）。テクスチャと物理演算はv66とバイト単位で一致した。Viewerでのループ再生と音声を伴う動作は未確認。

独自素材は権利の存在と保有の範囲で [CC BY 4.0](../../LICENSE.md)。音声は同梱していない。

## CMO3編集原本の復元

v67の編集原本は別途取得します。旧公開元の固定版から [`koyomi-v67.cmo3`](https://github.com/tyamada/manga-prompt-kit/blob/d6999fdacf27b9a398b18c4b18f5556c2ebe804e/live2d/koyomi/development/v67-breathing/koyomi-v67.cmo3) をダウンロードし、このREADMEと同じフォルダーに保存してください。

- 復元先（リポジトリ直下からの相対パス）　`development/v67-breathing/koyomi-v67.cmo3`
- SHA-256　`02ec54c3a08a79a742b228ea077e4481073cc098c85879a911599889fe92dabb`

取得したファイルのSHA-256が一致することを確認し、作業用コピーをCubism Editorで開きます。
