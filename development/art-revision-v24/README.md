> 制作コマンドの相対パスは、[旧版の配置を復元した作業フォルダー](https://github.com/tyamada/manga-prompt-kit/blob/3a568d0c6125bb6c2cb1d380d53bfb11c752becd/live2d/koyomi-legacy.md#restore-koyomi-688)を基準にしています。

# 小坂こよみ 全身原画修正版 v24 おじぎの描画順

全身原画修正版v23（`f27499a2d832b9bef87ef5809ade30ffe1bdd6e0`）のおじぎでは、`ParamRigBowTorso` の上限を1.5まで広げた際、両前腕袖・袖口・手の描画順のキーが1.0までのままでした。Mac版VTube Studioでは1.0を超える区間で、これらのパーツが胴体やスカートの裏に隠れました。

v24では1.5にも1.0と同じ手前側の描画順キーを追加しました。モーションは8本すべてv23とバイト単位で一致します。Cubism Coreでおじぎ257点と他のモーション1,086点を比較し、頂点位置がv23とすべて一致しました。[Cubism Coreの検証結果](verification/core-continuity.json)

[Mac版VTube Studioの比較動画](preview/koyomi-bow-v23-v24-vts-native-comparison.mp4)は左がv23、右がv24です。v23を確認したときと同じ固定画角で、等速と1/3倍速のおじぎを収録しました。動画は無音です。

| 動作時間 | 実機での確認結果 |
| --- | --- |
| 0.48秒 | 両手を太ももの前に寄せる姿勢が保たれ、手の肌色領域の中心は左右ともv23と1 px以内で一致しました。 |
| 0.96秒 | 深い前傾と下向きの視線を保ったまま、両前腕・袖口・手が見えます。両版で縦視線のAPI値は−1.0でした。 |
| 約0.64〜1.27秒 | v23で前腕と手が隠れた区間です。v24では切り替えの前後を含むコマ送りで、両手が見えることを確認しました。 |
| 1.43〜2.10秒 | 両手が太ももの前から体の脇へ戻り、待機姿勢に復帰しました。足裏下端の高さは全区間で一定でした。 |

[コマ送り画像](preview/native-bow-contact.jpg) · [実機の測定結果](verification/native-bow/native-bow-verification.json) · [API測定ログ](verification/native-bow/api-log.json) · [利用条件](runtime/koyomi-art-revision-v24/LICENSE.md)

[Cubism編集原本（CMO3）](koyomi-art-revision-v24.cmo3) · [SDK 5.0 model3.json](runtime/koyomi-art-revision-v24/koyomi-art-revision-v24.model3.json)

[採用音声I付き紹介動画](introduction/koyomi-v24-introduction-voice-i.mp4)（[時間別の内容と音声表記](introduction/README.md)）では自己紹介、手のひら返し、おじぎを全身と手元の拡大で確認できます。紹介動画の音声は **VOICEVOX:春日部つむぎ** です。[合成音声の利用条件](../../VOICE.md)が適用され、CC BY 4.0の対象外です。

VTube Studioで使うには、`runtime/koyomi-art-revision-v24/` をフォルダーごとアプリの `Live2DModels` にコピーします。モデルを読み込んで「おじぎ」のホットキーを実行できます。

## 編集原本を開く前に

原本を保管し、コピーをCubism Editorで開いてください。原本のSHA-256は[照合表](../../SHA256SUMS)で確認できます。

- **読み込み時の自動復旧**　Mac版Cubism Editor 5.3.05 FREE版でコピーを開くと、全106メッシュの原画参照が自動復旧されました。
- **保存・再読み込みは未検証**　FREE版の保存制限により、復旧後の保存と再読み込みは確認していません。配布するCMO3に復旧結果は上書きしていません。
- **制作素材一式は含まれません**　旧版の原画、待機姿勢の描画に使った旧ランタイム、再生成用の補助スクリプトなどが別途必要です。

## 再現

以下の再生成・修正前比較には、制作作業で使用した旧版の原画・ランタイムと共通の補助スクリプトが必要です。以下は制作当時の手順です。

1. `./build.sh /path/to/build` でCMO3とSDK 5.0ランタイムを書き出します。
2. `python3 source/check_bow.py runtime/koyomi-art-revision-v24 /path/to/core-continuity.json` で既存モーションとメッシュの位置を照合します。
3. `verification/native-bow/` の `capture_window.swift` を `swiftc -parse-as-library capture_window.swift -o capture-window` でコンパイルし、`record_pair.py stage STAGING_DIR` でv23・v24の比較用モデルを用意します。VTube Studioで公式APIによる録画を行い、`compare_pair.py CAPTURE_DIR OUTPUT_DIR` で比較を再生成します。

## 旧版の制作処理

v24の生成には原画修正版v1の部品表、v5の前処理、v23の実行モデルも必要です。 [復元手順と必要な素材](https://github.com/tyamada/manga-prompt-kit/blob/3a568d0c6125bb6c2cb1d380d53bfb11c752becd/live2d/koyomi-legacy.md#restore-koyomi-688)を確認し、以下の固定版を作業用コピーで使用してください。

[build.sh](https://github.com/tyamada/manga-prompt-kit/blob/3630f56434eb6263dd4e3f4d7d0e61261a67d394/live2d/koyomi/development/art-revision-v24/build.sh) · [source/BuildFresh.java](https://github.com/tyamada/manga-prompt-kit/blob/3630f56434eb6263dd4e3f4d7d0e61261a67d394/live2d/koyomi/development/art-revision-v24/source/BuildFresh.java) · [source/check_bow.py](https://github.com/tyamada/manga-prompt-kit/blob/3630f56434eb6263dd4e3f4d7d0e61261a67d394/live2d/koyomi/development/art-revision-v24/source/check_bow.py) · [source/derive_runtime.py](https://github.com/tyamada/manga-prompt-kit/blob/3630f56434eb6263dd4e3f4d7d0e61261a67d394/live2d/koyomi/development/art-revision-v24/source/derive_runtime.py) · [verification/native-bow/capture_window.swift](https://github.com/tyamada/manga-prompt-kit/blob/3630f56434eb6263dd4e3f4d7d0e61261a67d394/live2d/koyomi/development/art-revision-v24/verification/native-bow/capture_window.swift) · [verification/native-bow/compare_pair.py](https://github.com/tyamada/manga-prompt-kit/blob/3630f56434eb6263dd4e3f4d7d0e61261a67d394/live2d/koyomi/development/art-revision-v24/verification/native-bow/compare_pair.py) · [verification/native-bow/record_pair.py](https://github.com/tyamada/manga-prompt-kit/blob/3630f56434eb6263dd4e3f4d7d0e61261a67d394/live2d/koyomi/development/art-revision-v24/verification/native-bow/record_pair.py)
