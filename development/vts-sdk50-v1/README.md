# 小坂こよみ VTube Studio用開発版 v1

[通常配布版v38](../../README.md)をCubism Editor 5.3.05でSDK 5.0向けに書き出した開発版です。[導入手順と入力の割り当て](VTube-Studio.md)に沿って、用途ごとに別のフォルダーへ展開してください。

VTS版v1のCMO3編集原本は**非公開で保管**しており、下記のどちらのZIPにも含まれません。VTube Studioで使う場合は設定付きZIPを選んでください。制作の基になった[通常版v38の編集原本](../../README.md#通常版-v38-の編集原本を復元する)は別途取得できます。

| 用途 | 配布データ | 確認画像 |
| --- | --- | --- |
| VTube Studioで追従・表情・自己紹介を使う | [設定付きZIP](koyomi-vts-v1-sdk50-configured.zip) | [設定後の6表情](preview/expressions-configured.jpg) |
| Cubism Viewerで書き出し時の状態を確認する | [通常版ZIP](koyomi-vts-v1-sdk50.zip) | [書き出し時の6表情](preview/expressions.jpg) |

設定付き版では、Auto-Setupの11項目から追従用の `MouthSmile → ParamEyeLSmile` を外し、10項目に整理しました。視線を動かせるように表情04〜06から視線指定を外しています。同名ファイルを混ぜないでください。[検証記録](verification.json)の `configured/koyomi-vts-v1.vtube.json` は、設定付きZIP内の `koyomi-vts-v1-configured/koyomi-vts-v1.vtube.json` に対応します。[v2](../vts-sdk50-v2-short-blink/README.md)では短いまばたきの追従を調整しています。

## 比較と実機確認

旧公開元の制作時の `main`（`f7889fe`）とその履歴を調べ、顔向き、まばたき、口パク、6表情、髪揺れを採用音声Iと合わせて確認済みのv38（`5577dae`）を比較の基準に選びました。

[比較動画](preview/koyomi-v38-vts-comparison.mp4)は左がv38、右がv1です。Cubism Coreで顔と口の動きに同じ入力を使い、採用音声Iに合わせて描画しました。

[Cubism Coreでの比較記録](verification.json)では、顔の角度、目の開閉、視線、発話口を組み合わせた864通りで、v1の頂点と不透明度がv38と一致しました。

MacのSteam版VTube Studio 1.35.10では、公式APIから追従入力を送り、67条件で1,026サンプルを記録しました。定常状態の判定には各条件の最後の4点の中央値を使いました。6表情と顔の向き3通り（正面・左右8度）を組み合わせた18条件でも、閉眼・視線・開口の入力に応答しました。自己紹介をボタンで再生し、終了後に開口が0に戻ることも確認しました。実カメラ・マイクでの追従は未検証です。

初回の動作確認では、VTube Studio内での採用音声Iと口パクの同期は測定していません。その後の[同期試験](verification/vts-window-qa.md)では、音声の遅延を0に設定し、同じホットキーで音声と自己紹介モーションを再生しました。録画から推定した口の動きの遅れは、音声に対して冒頭が約9 ms、中盤と終盤が各約5 msで、いずれも録画の1フレーム未満でした。

- [測定値](verification/vts-window-qa.json)
- [APIの結果](verification/vts-api-results.json)・[追従の記録](verification/vts-tracking.csv)・[自己紹介の記録](verification/vts-introduction-motion.csv)

[モデルと資料の利用条件](LICENSE.md)を確認してください。ZIPに単体音声は含まれません。**VOICEVOX:春日部つむぎ**（ノーマル）の合成音声はCC BY 4.0の対象外です。[音声の出典と利用条件](../../VOICE.md)

## 固定版の配布ZIPと検証資料を照合する

設定付き・通常版のZIP 2件、導入案内と利用条件、比較動画1件、画像2件、検証資料6件の計13件を照合します。[固定版 `4ccb142`](https://github.com/tyamada/koyomi-live2d/tree/4ccb142e614e88d186bb8a478864b0af7d8d6ba8) を展開し、ルートで次のコマンドを実行してください。Python 3が必要です。

個別に取得する場合は、作業フォルダー直下に[固定版の SHA256SUMS](https://raw.githubusercontent.com/tyamada/koyomi-live2d/4ccb142e614e88d186bb8a478864b0af7d8d6ba8/SHA256SUMS) を保存し、対象ファイルを `development/vts-sdk50-v1/` 以下に元の階層のまま置きます。この場合は作業フォルダー直下で実行します。現行版の照合表とは内容が異なります。

```sh
python3 - <<'PY'
from hashlib import sha256
from pathlib import Path

folder = Path("development/vts-sdk50-v1")
files = '''LICENSE.md
VTube-Studio.md
koyomi-vts-v1-sdk50-configured.zip
koyomi-vts-v1-sdk50.zip
preview/expressions-configured.jpg
preview/expressions.jpg
preview/koyomi-v38-vts-comparison.mp4
verification/vts-api-results.json
verification/vts-introduction-motion.csv
verification/vts-tracking.csv
verification/vts-window-qa.json
verification/vts-window-qa.md
verification.json'''.splitlines()
checks = Path("SHA256SUMS").read_bytes()
if sha256(checks).hexdigest() != "35292c120fac5bd7266891617f1d9a06a22a69247025ec4aea5f9169b4211a7e":
    raise SystemExit("固定版の SHA256SUMS を使用してください")
expected = {line[66:]: line[:64] for line in checks.decode().splitlines()}
for name in files:
    path = folder / name
    if not path.is_file() or sha256(path.read_bytes()).hexdigest() != expected.get(str(path)):
        raise SystemExit(f"ファイルがないか、内容が一致しません　{path}")
    print("OK", path)
PY
```

最初に照合表自体を検証します。続いて各ファイルに `OK` が表示され、合計13件になれば一致です。
