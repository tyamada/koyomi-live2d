# 小坂こよみ v71 左の閉眼線の太さとカーブ

[v70](../v70-single-left-eyelid/README.md)の一本の閉眼線を使い、笑顔の強さに応じて中央の線を太くし、端へ向けて細くつなぎました。中央を持ち上げ、右の笑い目と並べたときの弧を近づけています。表情の途中では左右の線にわずかな差が残ります。

[実行用モデル](runtime/koyomi-v71.model3.json) · [編集原本の復元](#cmo3編集原本の復元) · [Viewer比較動画](preview/koyomi-v70-v71-viewer-comparison.mp4) · [閉眼時の比較画像](preview/viewer-blink-comparison.jpg)

[実行用フォルダー](runtime/)の全7件を、テクスチャのサブフォルダーも含めて同じ構成で取得します。Cubism Viewerで `runtime/koyomi-v71.model3.json` を開きます。呼吸だけを確認するには `Breathing`、左目の動きとまばたきを確認するには `SmileBlinkCheck` を再生します。

Cubism Coreで1,080通りを比較しました。変更は左閉眼線の形状だけです。左笑い目の別素材は表示されず、右目、口、胴体を含む他のメッシュの頂点と全メッシュの不透明度は一致しました。呼吸と確認モーションはv70と同じファイルです。[Coreの測定結果](verification.json)

比較動画の左はv70、右はv71です。両方とも音声スレッドの起動順を修正したCubism Viewer 5.3.05の実録画を使用しました。両テイクの冒頭を比較用にそろえ、右側のViewerが再生した音声を収録しています。各テイクで映像と音声の間の補正は行っていません。口の動きの遅れはv70が約0.036秒、v71が約0.040秒で、v71で発話途中に遅れが増える現象は確認されませんでした。[Viewerの測定結果](viewer-comparison.json)

独自素材と比較動画の映像は、権利の存在と保有の範囲で [CC BY 4.0](../../LICENSE.md) を適用します。比較動画の音声は **VOICEVOX:春日部つむぎ**（ノーマル）で、CC BY 4.0の対象外です。[VOICEVOX利用規約](https://voicevox.hiroshiba.jp/term/)・[春日部つむぎ公式規約](https://tsumugi-official.studio.site/rule)

[音声付き動画の出典と利用条件](../../VOICE.md)

## CMO3編集原本の復元

旧公開元の [`koyomi-v71.cmo3`](https://github.com/tyamada/manga-prompt-kit/blob/main/live2d/koyomi/development/v71-left-eyelid-curve/koyomi-v71.cmo3) を取得してください。下記のSHA-256が異なる場合は使用を控えてください。

- 復元先（リポジトリ直下からの相対パス）　`development/v71-left-eyelid-curve/koyomi-v71.cmo3`
- SHA-256　`6e47dec9a3b64579fdfa9f9e7b35b08f82a42b178a1c1e16059819614e4fcf16`

取得したファイルのSHA-256が一致することを確認し、作業用コピーをCubism Editorで開きます。

個人パスと一時フォルダーへの参照を相対パスに変更しました。埋め込みPNG 638枚はすべて変更前と同一です。[外部PSDの対応表](../../README.md#psd-references)を参照してください。

**2026年12月30日の確認**　Mac版 Cubism Editor 5.3.05 FREEで、修正前、修正版、修正版を閉じて開き直した後の初期表示を比較しました。キャンバスの同じ領域（1650 × 1210画素）で差は0画素でした。原画参照の自動復旧は修正前後とも0件でした。全モーションや外部PSDの再インポートは試していません。

**保存と再出力**　ワープデフォーマの変換の分割数が9×9の上限を超えるため、FREE版が保存とMOC3書き出しをキャンセルしました。Editorで保存したファイルの再読み込みと再出力結果の照合は未検証です。モデルの構造は維持しています。
