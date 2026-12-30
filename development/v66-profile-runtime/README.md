# 小坂こよみ v66 分割頭部の実行用試作

[編集原本の復元](#cmo3編集原本の復元) · [実行用モデル](runtime/koyomi-v65.model3.json) · [6状態の比較画像](runtime-check.jpg) · [Coreの確認結果](runtime-check.json)

[実行用フォルダー](runtime/)の全5件を、テクスチャのサブフォルダーも含めて同じ構成で取得します。Cubism Viewerで `runtime/koyomi-v65.model3.json` を開きます。v66のモデル設定ファイル名には、書き出し時の `v65` が残っています。ファイル名はそのまま使ってください。

v65から分割頭部3枚の描画順を499に調整し、Cubismでテクスチャアトラスに配置して書き出した。実行用ファイル名にはCubismで書き出した際の名前を使用している。

Cubism Coreで正面・右45度・中間・右80度を評価した。分割頭部は中間向きで表示され、他の3つの向きでは消える。中間向きでは分割パーツが目と口の後ろに描画され、襟の逆クリッピングが有効。閉眼と開口を静止状態で確認した。

中間向きと右80度の輪郭の差、あごから首の仕上げ、連続動作と6表情、採用音声Iとの同期は引き続き検証が必要。この試作には音声と表情・モーション設定を同梱していない。独自素材は権利の存在と保有の範囲で [CC BY 4.0](../../LICENSE.md)。

## CMO3編集原本の復元

v66の編集原本は別途取得します。旧公開元の固定版から [`koyomi-v66-editor.cmo3`](https://github.com/tyamada/manga-prompt-kit/blob/d6999fdacf27b9a398b18c4b18f5556c2ebe804e/live2d/koyomi/development/v66-profile-runtime/koyomi-v66-editor.cmo3) をダウンロードし、このREADMEと同じフォルダーに保存してください。

- 復元先（リポジトリ直下からの相対パス）　`development/v66-profile-runtime/koyomi-v66-editor.cmo3`
- SHA-256　`725284f74e0347353722a3d858f5768514fddb034863d5ddecef002a05459ca1`

取得したファイルのSHA-256が一致することを確認し、作業用コピーをCubism Editorで開きます。 Viewerで開く実行用モデルは `runtime/koyomi-v65.model3.json` です。
