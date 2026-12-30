# 小坂こよみ VTube Studio用開発版 v1

[通常配布版v38](../../README.md)をCubism Editor 5.3.05でSDK 5.0向けに書き出した開発版です。[導入手順と入力の割り当て](VTube-Studio.md)に沿って、用途ごとに別のフォルダーへ展開してください。

| 用途 | 配布データ | 確認画像 |
| --- | --- | --- |
| VTube Studioで追従・表情・自己紹介を使う | [設定付きZIP](koyomi-vts-v1-sdk50-configured.zip) | [設定後の6表情](preview/expressions-configured.jpg) |
| Cubism Viewerで書き出し時の状態を確認する | [通常版ZIP](koyomi-vts-v1-sdk50.zip) | [書き出し時の6表情](preview/expressions.jpg) |

設定付き版では視線を動かせるように表情04〜06から視線指定を外しています。同名ファイルを混ぜないでください。[検証記録](verification.json)の `configured/koyomi-vts-v1.vtube.json` は、設定付きZIP内の `koyomi-vts-v1-configured/koyomi-vts-v1.vtube.json` に対応します。[v2](../vts-sdk50-v2-short-blink/README.md)では短いまばたきの追従を調整しています。

## 比較と実機確認

[比較動画](preview/koyomi-v38-vts-comparison.mp4)は左がv38、右がv1です。Cubism Coreで顔と口の動きに同じ入力を使い、採用音声Iに合わせて描画しました。

VTube Studioでの確認にはAPI入力を使いました。実カメラ・マイクでの追従は未検証です。

- [画面での確認結果](verification/vts-window-qa.md)・[測定値](verification/vts-window-qa.json)
- [APIの結果](verification/vts-api-results.json)・[追従の記録](verification/vts-tracking.csv)・[自己紹介の記録](verification/vts-introduction-motion.csv)

[モデルと資料の利用条件](LICENSE.md)を確認してください。ZIPに単体音声は含まれません。**VOICEVOX:春日部つむぎ**（ノーマル）の合成音声はCC BY 4.0の対象外です。[音声の出典と利用条件](../../VOICE.md)
