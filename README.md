# 『ためし部』小坂こよみ Live2D

[モデル紹介・表情の切り替え](https://tyamada.github.io/koyomi-live2d/) · [動作比較](https://tyamada.github.io/koyomi-live2d/#motions) · [利用条件](LICENSE.md)

こまいろ日和（Komairo Hiyori）／校内くらし試作部が制作する、小坂こよみのLive2Dモデルと動作検証の記録です。

モデルの配布と[開発版の案内](development/README.md)はこのリポジトリで更新します。[旧版の制作記録と復元手順](https://github.com/tyamada/manga-prompt-kit/blob/main/live2d/koyomi-legacy.md)から、過去の配布物や検証用ツールの取得方法を確認できます。

通常版は **v38** です。[実行モデル一式](runtime/)を取得し、フォルダー構成を保ったまま Cubism Viewer で `runtime/koyomi.model3.json` を開いてください。[表情の一覧](preview/six-expressions.jpg)と[音声設定](audio/README.md)も参照できます。

[開発版一覧](development/)には、通常版とは別に40件の実行モデルがあります。[自己紹介 v50](development/phase-2-5/point-intro-v50/) · [全身原画修正版 v24](development/art-revision-v24/) · [3Dボーン v2 r22](development/3d-bone-v2-r22/)

## 旧版のCMO3編集原本の保管と復元

v31・v45〜v49・v53・v66・v67のCMO3編集原本9件は、保管用のコピーを非公開で管理しています。過去に公開した原本は、現在も旧リポジトリの履歴から取得できます。

各版の固定リンクから原本を取得し、SHA-256が一致することを確認してから、指定の場所に作業用コピーを置いてください。

**版別の復元手順**　[v31](#v27v31のcmo3編集原本の復元) · [v45](development/v45-nose-contour-study/README.md) · [v46](development/v46-side-hair-study/README.md) · [v47](development/v47-intermediate-contour-study/README.md) · [v48](development/v48-v42-rig-transfer-study/README.md) · [v49](development/v49-mid-rig-expression-study/README.md) · [v53](development/v53-far-eye-study/README.md) · [v66](development/v66-profile-runtime/README.md) · [v67](development/v67-breathing/README.md)

## 通常版 v38 の編集原本を復元する

1. 同梱の [koyomi-v38.cmo3](source/koyomi-v38.cmo3) を使います。[旧公開元のCMO3編集原本](https://github.com/tyamada/manga-prompt-kit/blob/e0fc708a20863d0e32aa4544b7db9c9e896f6db5/live2d/koyomi/source/koyomi-v38.cmo3)と同じ内容です。
2. 作業用コピーのルートを基準に、`source/koyomi-v38.cmo3` として保存します。[39層の統合PSD](source/koyomi-v38.psd) と [層一覧](source/layers.json) と同じフォルダーです。
3. CMO3のSHA-256が `4263c1ef4c6f4526810d204f9f97ce25641bfd32703a0a598b80701a3cc16fc2` と一致することを確認し、コピーをCubism Editorで開きます。

[v38の採用音声と制作素材の照合記録](verification/v38-adoption.json)には、v36から引き継いだ統合PSDの取得先とSHA-256を記載しています。両版のPSDは同一内容です。個別に取得する場合は、使用する版に合わせて次の場所に保存してください。

| 固定版のPSD | リポジトリ直下からの保存先 |
| --- | --- |
| [v36](https://github.com/tyamada/koyomi-live2d/blob/82b89daec16cac482723a39b8d7e3cbfac7f674a/development/v36-left-depth-study/source/koyomi-v36.psd) | `development/v36-left-depth-study/source/koyomi-v36.psd` |
| [v38](https://github.com/tyamada/koyomi-live2d/blob/82b89daec16cac482723a39b8d7e3cbfac7f674a/source/koyomi-v38.psd) | `source/koyomi-v38.psd` |

現在の同梱ファイルは [SHA256SUMS](SHA256SUMS) で照合できます。[制作時の検証台帳](verification/files.json) は当時のファイル構成と照合値を記録しています。

### 原画と制作記録をたどる

[制作・確認記録（v21〜v44）](guides/production.md)では、各版で変更した箇所と検証範囲を確認できます。v38の[原画パーツ](source/parts/)と[編集原本の再出力結果](verification/editor-roundtrip.json)は、復元後に素材と書き出し結果を照合するときに使います。

| 確認したい箇所 | 統合PSD・設定 | 追加素材と照合記録 |
| --- | --- | --- |
| 初期の原画分割 | [v17の原画PSD](source/koyomi-v17.psd) | v21の編集原本で選ぶ原画名は `こよみ_元絵境界分割_v17.psd` |
| 笑顔の目 | [v25](source/koyomi-v25.psd) | [笑顔の目の追加PSD](source/happy-eyes.psd) |
| 毛束の分割と揺れ | [v26](source/koyomi-v26.psd)・[v27](source/koyomi-v27.psd) | [毛束の追加PSD](source/hair-strands-add.psd)・[毛束の照合結果](source/strands-check.json) |
| 正面の顔立ち | [v31の35層PSD](source/koyomi-v31.psd) | 首と肌、毛束、笑顔の目を個別に編集する際は、35層を一括で差し替えないでください。 |
| 左向きの重なり | [v36の設定](source/rig-notes-v36.json) | [左向きの原画記録](source/left-overlap-source.json)・[重なりの追加PSD](source/left-overlap-add.psd) |

### 旧編集原本にPSDを再インポートする

下表の同梱CMO3を再編集するときは、原本を残して作業用コピーを開きます。下表のパスはこのリポジトリのルートからの相対位置です。PSDはファイル名を変えずに保存し、Cubism Editorの再インポートで右端の原画名を選んで差し替えます。アートメッシュを新規追加すると、絵が二重に表示される場合があります。

| 同梱の編集原本と出典 | 取得するPSDと保存先 | Editorで選ぶ既存の原画名 |
| --- | --- | --- |
| [`source/koyomi-v21.cmo3`](source/koyomi-v21.cmo3) · [出典](https://github.com/tyamada/manga-prompt-kit/blob/b83cc52fc0656a5d9e95ed630fb8f969228c7ae8/live2d/koyomi/source/koyomi-v21.cmo3) | [`source/koyomi-v17.psd`](source/koyomi-v17.psd) | `こよみ_元絵境界分割_v17.psd` |
| [`source/koyomi-v25.cmo3`](source/koyomi-v25.cmo3) · [出典](https://github.com/tyamada/manga-prompt-kit/blob/b83cc52fc0656a5d9e95ed630fb8f969228c7ae8/live2d/koyomi/source/koyomi-v25.cmo3) | [`source/happy-eyes.psd`](source/happy-eyes.psd) | `happy-eyes.psd` |
| [`source/koyomi-v26.cmo3`](source/koyomi-v26.cmo3) · [出典](https://github.com/tyamada/manga-prompt-kit/blob/b83cc52fc0656a5d9e95ed630fb8f969228c7ae8/live2d/koyomi/source/koyomi-v26.cmo3) | [`source/hair-strands-add.psd`](source/hair-strands-add.psd) | `hair-strands-add.psd` |
| [`source/koyomi-v38.cmo3`](source/koyomi-v38.cmo3) · [出典](https://github.com/tyamada/manga-prompt-kit/blob/b83cc52fc0656a5d9e95ed630fb8f969228c7ae8/live2d/koyomi/source/koyomi-v38.cmo3) | [`source/left-overlap-add.psd`](source/left-overlap-add.psd) | `left-overlap-add.psd` |

v21ではファイル名とEditorの表示名が異なります。[v22の毛束](development/v22-hair-profile/README.md)にも同じ違いがあります。開発版の手順は各版のREADMEに記載しています。

#### 原本別の試験結果

| 版 | 差し替えた層数 | 保存・再読み込み | 未変更のコピーとの表示比較 |
| --- | ---: | --- | --- |
| v21 | 26 | 成功 | 差あり。旧PSDを使った場合との差は0画素 |
| v25 | 2 | 成功 | 差あり。旧PSDを使った場合との差は0画素 |
| v26 | 7 | 成功 | 差あり。旧PSDを使った場合との差は0画素 |
| v38 | 2 | 成功 | 一致 |

開発版の個別結果は[v22](development/v22-hair-profile/README.md#psdの再インポート)、[v32](development/v32-profile-rig/README.md#psdの再インポート)、[v33](development/v33-smooth-turn/README.md#psdの再インポート)、[v34](development/v34-depth-study/README.md#psdの再インポート)、[v36](development/v36-left-depth-study/README.md#psdの再インポート)、[v37](development/v37-right80-study/README.md#psdの再インポート)、[v39](development/v39-right80-continuous/README.md#psdの再インポート)、[v40](development/v40-right80-switching/README.md#psdの再インポート)、[v42](development/v42-mid60-rig/README.md#psdの再インポート)、[v44](development/v44-eye-skin-study/README.md#psdの再インポート)、[v50](development/v50-collar-clip-study/README.md#psdの再インポート)を参照してください。v34は2件を別々に試しました。

**過去の確認範囲**　2026年12月30日、Mac版 Cubism Editor 5.3.05 FREEで同梱の15原本を複製し、PSD 16件を1件ずつ既存の原画に再インポートしました。未使用原画を残して保存し、閉じてから開き直しました。延べ156層のIDと名前の一致、保存、再読み込みを確認しました。11件では未変更のコピーと比べて表示に差が出ました。この11件は旧PSDと新PSDで再インポートした結果を比較し、画面の共通領域（1088 × 1144画素）で差は0画素でした。未変更時との差の原因は未特定です。全モーション、非表示部分の全画素、実行モデルの再出力はこの試験に含みません。

## v27〜v31のCMO3編集原本の復元

v27〜v30の編集原本を制作記録として `source/` に同梱しています。**この4版について、原画の再インポート後の保存・再読み込みは未検証です。** v31は引き続き旧公開元の固定版から取得し、下表の位置に保存してください。どの版もSHA-256を照合し、原本を残して作業用コピーをCubism Editorで開きます。

| 編集原本・出典 | 配置先（リポジトリ直下からの相対パス） | SHA-256 |
|---|---|---|
| [v27 のCMO3](source/koyomi-v27.cmo3) · [旧公開元](https://github.com/tyamada/manga-prompt-kit/blob/d6999fdacf27b9a398b18c4b18f5556c2ebe804e/live2d/koyomi/source/koyomi-v27.cmo3) · [制作記録](verification/v27-runtime.json) | `source/koyomi-v27.cmo3` | `7d4436ee82aff5a409b7c6a1a026826bbc3fa056b400fca532b09b20c545856c` |
| [v28 のCMO3](source/koyomi-v28.cmo3) · [旧公開元](https://github.com/tyamada/manga-prompt-kit/blob/d6999fdacf27b9a398b18c4b18f5556c2ebe804e/live2d/koyomi/source/koyomi-v28.cmo3) · [制作記録](verification/v28-runtime.json) | `source/koyomi-v28.cmo3` | `001e55ad13ef0dbc18caadd2e4f80bd4bd93318aa7c5930cc498d7585d3567d3` |
| [v29 のCMO3](source/koyomi-v29.cmo3) · [旧公開元](https://github.com/tyamada/manga-prompt-kit/blob/d6999fdacf27b9a398b18c4b18f5556c2ebe804e/live2d/koyomi/source/koyomi-v29.cmo3) · [制作記録](verification/v29-runtime.json) | `source/koyomi-v29.cmo3` | `2d9161154ad7025b315efda97585e24cf694b30267e70f6e204a9ee6e4648153` |
| [v30 のCMO3](source/koyomi-v30.cmo3) · [旧公開元](https://github.com/tyamada/manga-prompt-kit/blob/d6999fdacf27b9a398b18c4b18f5556c2ebe804e/live2d/koyomi/source/koyomi-v30.cmo3) · [制作記録](verification/v30-runtime.json) | `source/koyomi-v30.cmo3` | `ee9be968b055b732fcaf2e6c0e819da7e9fa04eb89534469e39a29ed94d57da9` |
| [v31 のCMO3](https://github.com/tyamada/manga-prompt-kit/blob/d6999fdacf27b9a398b18c4b18f5556c2ebe804e/live2d/koyomi/source/koyomi-v31.cmo3) | `source/koyomi-v31.cmo3` | `4ff8ed362fbe9fc8d7b915f6766c423a5c7502b493e390012a8c8573f887ea76` |

v27〜v30の原画を確認する際は、[v27の35層PSD](source/koyomi-v27.psd)と[版ごとの変更内容](guides/production.md)を参照してください。v29の制作記録にある `koyomi-v29-mouth.cmo3` は同梱の `koyomi-v29.cmo3` と容量・SHA-256が一致します。

v31の[35層の統合PSD](source/koyomi-v31.psd)は原画の比較用です。編集原本と同じ `source/` に置き、35層を一括で差し替えないでください。

## 全身原画版の配布ZIPと編集原本

VTube Studio用のSDK 5.0モデルです。改訂版（migration-r1）では、旧ZIP内の `LICENSE.md` を移行先の利用条件に更新しました。モデルとモーションは旧ZIPと同じです。

| 全身原画版 | モデル | ZIPの照合ファイル | 編集原本 |
|---|---|---|---|
| [v3](development/illustration-fullbody-v3/README.md) | [改訂版ZIP](development/illustration-fullbody-v3/koyomi-illustration-v3-vts-sdk50-migration-r1.zip) | [SHA-256](development/illustration-fullbody-v3/koyomi-illustration-v3-vts-sdk50-migration-r1.zip.sha256) | [CMO3](development/illustration-fullbody-v3/koyomi-illustration-v3.cmo3) |
| [v6](development/illustration-fullbody-v6/README.md) | [改訂版ZIP](development/illustration-fullbody-v6/koyomi-illustration-v6-vts-sdk50-migration-r1.zip) | [SHA-256](development/illustration-fullbody-v6/koyomi-illustration-v6-vts-sdk50-migration-r1.zip.sha256) | [CMO3](development/illustration-fullbody-v6/koyomi-illustration-v6.cmo3) |
| [v9](development/illustration-fullbody-v9/README.md) | [改訂版ZIP](development/illustration-fullbody-v9/koyomi-illustration-v9-vts-sdk50-migration-r1.zip) | [SHA-256](development/illustration-fullbody-v9/koyomi-illustration-v9-vts-sdk50-migration-r1.zip.sha256) | [CMO3](development/illustration-fullbody-v9/koyomi-illustration-v9.cmo3) |

CMO3はZIPとは別に配布しています。3版ともMac版Cubism Editor 5.3.05 FREE版で読み込み時に原画参照の自動復旧を確認しました。保存制限があるため、編集後の保存と再読み込みは未検証です。詳細は各版のREADME、原本の照合値は[SHA256SUMS](SHA256SUMS)をご覧ください。

## 3Dボーン版とVTS版の改訂版ZIP

展開前に各版のSHA-256を確認してください。旧版から変更したファイルは同梱の `LICENSE.md` だけです。導入方法と旧版の確認記録は版名から開けます。

| 版 | 配布ファイル | 照合ファイル |
|---|---|---|
| [3Dボーンv2 r13](development/3d-bone-v2-r13/README.md) | [改訂版ZIP](development/3d-bone-v2-r13/koyomi-bone-v2-rebuilt-r13-VTS-tail-migration-r1.zip) | [SHA-256](development/3d-bone-v2-r13/koyomi-bone-v2-rebuilt-r13-VTS-tail-migration-r1.zip.sha256) |
| [3Dボーンv2 r22](development/3d-bone-v2-r22/README.md) | [改訂版ZIP](development/3d-bone-v2-r22/koyomi-bone-v2-rebuilt-r22-migration-r1.zip) | [SHA-256](development/3d-bone-v2-r22/koyomi-bone-v2-rebuilt-r22-migration-r1.zip.sha256) |
| [VTS版 v3](development/vts-sdk50-v3-tracking/README.md) | [改訂版ZIP](development/vts-sdk50-v3-tracking/koyomi-vts-v3-sdk50-migration-r1.zip) | [SHA-256](development/vts-sdk50-v3-tracking/koyomi-vts-v3-sdk50-migration-r1.zip.sha256) |
| [VTS版 v5](development/vts-sdk50-v5-full-body-gestures/README.md) | [改訂版ZIP](development/vts-sdk50-v5-full-body-gestures/koyomi-vts-v5-full-body-gestures-sdk50-migration-r1.zip) | [SHA-256](development/vts-sdk50-v5-full-body-gestures/koyomi-vts-v5-full-body-gestures-sdk50-migration-r1.zip.sha256) |
| [VTS版 v27](development/vts-sdk50-v27-sleeve-elbow-continuity/README.md) | [改訂版ZIP](development/vts-sdk50-v27-sleeve-elbow-continuity/koyomi-vts-v27-sleeve-elbow-continuity-sdk50-migration-r1.zip) | [SHA-256](development/vts-sdk50-v27-sleeve-elbow-continuity/koyomi-vts-v27-sleeve-elbow-continuity-sdk50-migration-r1.zip.sha256) |

## 全身原画修正版とVTS版の編集原本

| 版 | 編集原本 | 読み込み時の自動復旧 |
|---|---|---|
| [全身原画修正版v24](development/art-revision-v24/README.md) | [CMO3](development/art-revision-v24/koyomi-art-revision-v24.cmo3) | 原画参照106件 |
| [VTS版v5](development/vts-sdk50-v5-full-body-gestures/README.md) | [CMO3](development/vts-sdk50-v5-full-body-gestures/koyomi-vts-v5.cmo3) | 原画参照4件、パラメータ階層2件 |
| [VTS版v27](development/vts-sdk50-v27-sleeve-elbow-continuity/README.md) | [CMO3](development/vts-sdk50-v27-sleeve-elbow-continuity/koyomi-vts-v27.cmo3) | 原画参照171件、パラメータ階層2件 |

3版ともFREE版の保存制限により、復旧後の保存・再読み込みは未検証です。制作素材一式は含まれません。各版のREADMEに確認内容と同梱範囲を記載しています。

<a id="psd-references"></a>

### 編集原本6件のPSD参照

v69〜v72とVTS版v5・v27では、ユーザーフォルダーを指す11件と一時フォルダーを指す2件を、下表の相対パスに変更しました。元のPSD名と埋め込み画像は維持しています。表は外部原画を手動で再指定するときの対応表です。初期表示の確認には埋め込み画像を使用しました。外部PSDの自動接続や再インポート後の表示は未確認です。

| CMO3内の参照先 | 制作時の参照ファイルとのSHA-256照合 |
|---|---|
| `psd/01/happy-eyes.psd` | [同一PSD](source/happy-eyes.psd) |
| `psd/02/hair-strands-add.psd` | [同一PSD](source/hair-strands-add.psd) |
| `psd/03/neck-update-original-layers.psd` | [同一PSD](development/v33-smooth-turn/source/neck-update-original-layers.psd) |
| `psd/04/depth-overlap-add.psd` | [同一PSD](development/v34-depth-study/source/depth-overlap-add.psd) |
| `psd/05/left-overlap-add.psd` | [同一PSD](source/left-overlap-add.psd) |
| `psd/06/right80-continuous-add.psd` | [同一PSD](development/v40-right80-switching/source/right80/right80-continuous-add.psd) |
| `psd/07/skin-clean-add.psd` | [同一PSD](development/v44-eye-skin-study/source/skin-clean-add.psd) |
| `psd/08/right60-rig-parts.psd` | [同一PSD](development/v42-mid60-rig/source/right60-rig-parts.psd) |
| `psd/09/collar-clip.psd` | [同一PSD](development/v50-collar-clip-study/source/collar-clip.psd) |
| `psd/10/right60-rig-parts.psd` | 08と同名ですが内容が異なります。08では代用できません。 |
| `psd/11/koyomi-v56-body-mapped.psd` | 元の参照先にファイルがなく、同一性を確認できません。 |
| `psd/12/koyomi-v57-body-corrected.psd` | 元の参照先にファイルがなく、同一性を確認できません。 |
| `psd/13/koyomi-v62-intermediate-head.psd` | 元の参照先にファイルがなく、同一性を確認できません。 |

## 通常版と過去の動作確認

[v68の表情と体の傾き](development/v68-introduction-rig/)・[v70のViewer音声同期](development/v70-single-left-eyelid/)・[VTube Studio用v1](development/vts-sdk50-v1/)・[短いまばたきに対応したv2](development/vts-sdk50-v2-short-blink/)

[VTS版v3の制作記録](development/vts-sdk50-v3-tracking/README.md)では、[v2・v3の眉と胴体の比較（無音・16秒）](docs/media/koyomi-v2-v3-brow-body-comparison.mp4)と[v3の採用音声I付き自己紹介（約9秒）](docs/media/koyomi-v3-voice-i-combined.mp4)を確認できます。

収録動画は全102本です。通常版と過去の確認動画16本、[開発版](development/)の確認動画73本、下表の全身モデルなどの紹介・比較動画13本があります。

音声は **VOICEVOX:春日部つむぎ** です。[合成音声の利用条件](VOICE.md)が適用されます。30秒版では冒頭の約9秒に自己紹介が入り、その後は無音で表情が変わります。

v38の測定結果は[左右の連続シーン](verification/both-video-verification.json)と[左斜めのシーン](verification/l45-video-verification.json)に分けて記録しています。どちらも音声に対する口の遅れは約12ミリ秒で、30fpsの1フレーム（約33ミリ秒）未満です。肩の4領域で測った最大移動量は0ピクセルでした。

![v38のまばたきと口の開閉](preview/blink-mouth-check.jpg)

中間向きの輪郭と顎の調整は、[v47の採用音声I付き確認動画](development/v47-intermediate-contour-study/preview/study-turn-speaker-30s.mp4)で確認できます。

| 内容 | 音声付き | 無音 |
|---|---|---|
| 自己紹介（9.5秒） | [再生](preview/self-introduction.mp4) | [再生](preview/self-introduction-silent.mp4) |
| 左右の動きと6表情（30秒） | [再生](preview/showcase-30s.mp4) | [再生](preview/showcase-30s-silent.mp4) |
| 左斜めと6表情（30秒） | [再生](preview/showcase-l45-30s.mp4) | [再生](preview/showcase-l45-30s-silent.mp4) |

部位別の確認動画はすべて無音です。

- 顔と表情　[顔向き](preview/head-turn-check.mp4) · [視線](preview/gaze-check.mp4) · [眉](preview/brow-check.mp4) · [眉の角度](preview/brow-angle-check.mp4) · [口](preview/mouth-check.mp4) · [表情](preview/expression-test.mp4)
- 髪と物理演算　[髪の動き](preview/hair-test.mp4) · [毛束](preview/hair-strands-check.mp4) · [物理演算あり](preview/physics-on.mp4) · [物理演算なし](preview/physics-off.mp4)

### 開発版の比較動画

3Dボーン版の低速比較は無音です。フェーズ2.5の5本は採用音声I（**VOICEVOX:春日部つむぎ**）を使用しています。

| 比較内容 | 動画 | 制作・検証記録 |
|---|---|---|
| r21・r22の手の低速比較 | [再生](development/3d-bone-v2-r22/r22-comparison.mp4) | [詳細](development/3d-bone-v2-r22/README.md) |
| 表情の中間原画 | [再生](development/phase-2-5/expression-bridge-middle-refined/verification/koyomi-surprise-idea-middle-retake-vts-comparison.mp4) | [詳細](development/phase-2-5/expression-bridge-middle-refined/README.md) |
| 手のひら返し v5 | [再生](development/phase-2-5/palm-return-v5/koyomi-palm-return-v5-vts-comparison-voice-i.mp4) | [詳細](development/phase-2-5/palm-return-v5/README.md) |
| 自己紹介 v23 | [再生](development/phase-2-5/point-intro-v23/koyomi-point-intro-v23-vts-comparison-voice-i.mp4) | [詳細](development/phase-2-5/point-intro-v23/README.md) |
| 自己紹介 v50 | [再生](development/phase-2-5/point-intro-v50/koyomi-point-intro-v50-vts-comparison-voice-i.mp4) | [詳細](development/phase-2-5/point-intro-v50/README.md) |
| おじぎの影 | [再生](development/phase-2-5/showcase-shadow-density/shadow-density-vts-comparison-voice-i.mp4) | [詳細](development/phase-2-5/showcase-shadow-density/README.md) |

## 紹介動画と動作比較

7版の動画13本とWebVTT字幕4件を収録しています。字幕は同名のMP4と一緒に取得し、WebVTT対応プレーヤーで読み込めます。

| 版 | 音声付き | 無音の比較 | 字幕 |
|---|---|---|---|
| [3Dボーンv2 r22](development/3d-bone-v2-r22/introduction/README.md) | [全身紹介](development/3d-bone-v2-r22/introduction/koyomi-3d-bone-v2-r22-introduction.mp4) · [構造比較](development/3d-bone-v2-r22/introduction/koyomi-3d-bone-v2-r22-structure.mp4) | — | 画面内に表示 |
| [全身原画修正版 v24](development/art-revision-v24/README.md) | [紹介](development/art-revision-v24/introduction/koyomi-v24-introduction-voice-i.mp4) | [おじぎ](development/art-revision-v24/preview/koyomi-bow-v23-v24-vts-native-comparison.mp4) | 画面内に表示 |
| [全身原画版 v3](development/illustration-fullbody-v3/README.md) | [実機](development/illustration-fullbody-v3/preview/koyomi-illustration-v3-native-voice-i.mp4) | [袖](development/illustration-fullbody-v3/preview/koyomi-sleeve-v2-v3-comparison.mp4) | [音声表記](development/illustration-fullbody-v3/preview/koyomi-illustration-v3-native-voice-i.vtt) |
| [全身原画版 v6](development/illustration-fullbody-v6/README.md) | [実機](development/illustration-fullbody-v6/preview/koyomi-illustration-v6-native-voice-i.mp4) | [6動作](development/illustration-fullbody-v6/preview/koyomi-v5-v6-poses-comparison.mp4) | [動作の区切り](development/illustration-fullbody-v6/preview/koyomi-illustration-v6-native-voice-i.vtt) |
| [全身原画版 v9](development/illustration-fullbody-v9/README.md) | [紹介](development/illustration-fullbody-v9/introduction/koyomi-v9-introduction-tsumugi.mp4)・[実機](development/illustration-fullbody-v9/preview/koyomi-v9-vts-native-voice-i.mp4) | — | [紹介の台詞](development/illustration-fullbody-v9/introduction/koyomi-v9-introduction-tsumugi.vtt)・[実機の動作](development/illustration-fullbody-v9/preview/koyomi-v9-vts-native-voice-i.vtt) |
| [SDK 5.0 v27](development/vts-sdk50-v27-sleeve-elbow-continuity/README.md) | [実機](development/vts-sdk50-v27-sleeve-elbow-continuity/preview/koyomi-v27-vtube-studio-voice-i.mp4) | — | — |
| [SDK 5.0 v5](development/vts-sdk50-v5-full-body-gestures/README.md) | [身振り](development/vts-sdk50-v5-full-body-gestures/preview/koyomi-v5-voice-i-gestures.mp4) | [全身ポーズ](development/vts-sdk50-v5-full-body-gestures/preview/koyomi-v4-v5-gestures-comparison.mp4) | — |

旧配布ZIP・一部の制作補助ファイルは含みません。ほかの実機動画は[従来のモデル紹介ページ](https://tyamada.github.io/manga-prompt-kit/#koyomi-vtube-studio)で確認できます。

## 利用条件と表記

- [利用条件](LICENSE.md)　独自のモデル、原画、モーション、映像などには、権利を保有する範囲で CC BY 4.0 を適用します。
- [クレジットと表記例](CREDITS.md)　使用した素材の作者・出典・ライセンスを示し、変更した場合はその旨を明記してください。
- [音声付き動画の索引](VOICE.md)　合成音声 **VOICEVOX:春日部つむぎ** は CC BY 4.0 の対象外です。音声付き55本の出典と旧公開元の記録を掲載しています。単体音声は同梱しません。

## ファイルの構成

[原画と分割素材](source/) · [確認用画像](preview/) · [検証記録](verification/) · [制作資料](guides/) · [照合用SHA-256](SHA256SUMS)

[GitHub Pages用のファイル](docs/)は、取得後に `docs/index.html` をブラウザで開いて確認できます。外部の動画・資料の閲覧にはネット接続が必要です。
