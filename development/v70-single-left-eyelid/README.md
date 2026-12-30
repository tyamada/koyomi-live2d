> **旧版の制作記録**　手順に登場する制作ツール・分割原本・旧版ZIPなどは初回移行版に含まれません。

# 小坂こよみ v70 左目の閉眼線

[v69](../v69-smile-blink/README.md) をCubism Viewer 5.3.05で再生し、閉眼直前の左目に通常線と笑い目の線が重なることを確認しました。v70は閉眼線のメッシュを細分化し、同じ一本の線を `ParamEyeLSmile` に応じて曲げます。左目は右の専用笑い目より細い線に見えます。既存のパラメータID、既定値、範囲は維持しました。

[実行用モデル](runtime/koyomi-v70.model3.json) · [編集原本の復元](#cmo3編集原本の復元) · [Viewerでの閉眼直前の比較](preview/viewer-closure.jpg) · [音声付きの比較試写](preview/koyomi-v69-v70-comparison.mp4)

[実行用フォルダー](runtime/)の全7件を、テクスチャのサブフォルダーも含めて同じ構成で取得します。Cubism Viewerで `runtime/koyomi-v70.model3.json` を開きます。呼吸だけを確認するには `Breathing`、左目の動きとまばたきを確認するには `SmileBlinkCheck` を再生します。この手順はモデル単体の起動用です。音声同期の試験で使ったViewerの起動補正は含みません。

Viewerで両版に同じ姿勢を適用しました。左目の開き0.008、左笑い目0.65、呼吸1、体Z＋2、開口0.45です。v70では左目が一本の線で表示されました。実行用モデルの `SmileBlinkCheck` には、呼吸、体の傾き、開口とまばたきを重ねた12秒の確認モーションを登録しています。

比較試写はCubism Coreで同じ画角・モーションと音源を使って描画したもので、左がv69、右がv70です。音声から求めた開口値と音声トラックは同じ時間軸を使います。Viewerでの同期は下記の実録画で検証しました。Cubism Coreで1,080通りを検査し、左閉眼線と左笑い目素材以外の頂点・不透明度は一致しました。[検証記録](verification.json)

独自素材と映像は権利の存在と保有の範囲で [CC BY 4.0](../../LICENSE.md) を適用します。試写の音声は **VOICEVOX:春日部つむぎ**（ノーマル）で、CC BY 4.0の対象外です。[VOICEVOX利用規約](https://voicevox.hiroshiba.jp/term/)・[春日部つむぎ公式規約](https://tsumugi-official.studio.site/rule)

## Viewerでの音声同期

**修正前の同期不具合**を確認するための[標準Viewerの録画](preview/viewer-v70-audio-check.mp4)と[測定記録](viewer-sync-check.json)です。音声より口が冒頭で約0.928秒、後半で約1.258秒先に動きます。同期を修正した結果は次の録画で確認できます。両録画の音声は **VOICEVOX:春日部つむぎ**（ノーマル）で、CC BY 4.0の対象外です。

[起動順を修正したViewerでの実録画](preview/viewer-v70-synchronized.mp4) · [修正後の測定結果](viewer-sync-fixed.json)

### 同期試験の再現条件

試験にはMac版Cubism Viewer 5.3.05、JDK 17以降、FFmpeg、Python 3を使いました。通常のモデル再生には、以下の起動補正や音声の準備は不要です。

1. 制作時の `SmileBlinkCheck` 用WAV（VOICEVOX:春日部つむぎ）を別途用意します。スクリプトが先頭12秒を取り出します。録画後に音声を差し替えると、再生時の同期を検証できません。
2. [固定版の実行モデル7件](https://github.com/tyamada/koyomi-live2d/tree/57d053836cf6b169c1e3cdc5e6a3a9b3f9d341ff/development/v70-single-left-eyelid/runtime)をテクスチャのサブフォルダーごと用意します。
3. 旧公開元の [start-viewer.sh](https://github.com/tyamada/manga-prompt-kit/blob/b14f32b9d38d048f16059aa1b55303348662fe8b/live2d/koyomi/development/v70-single-left-eyelid/viewer-sync/start-viewer.sh) と [AudioStartup.java](https://github.com/tyamada/manga-prompt-kit/blob/b14f32b9d38d048f16059aa1b55303348662fe8b/live2d/koyomi/development/v70-single-left-eyelid/viewer-sync/AudioStartup.java) を同じ `viewer-sync` フォルダーに保存します。この2件と単体WAVは本リポジトリに含まれません。

#### 音声付きで起動する

本リポジトリの直下から起動する場合は、次の例のスクリプトとWAVのパスを置き換えてください。モデルを別の場所に置いた場合は、`KOYOMI_V70_RUNTIME` に `koyomi-v70.model3.json` があるフォルダーを指定します。

```bash
KOYOMI_V70_RUNTIME="$PWD/development/v70-single-left-eyelid/runtime" bash "/path/to/viewer-sync/start-viewer.sh" "/path/to/narration.wav"
```

旧公開元の配置を保ち、同じ親フォルダーに `manga-prompt-kit` と `koyomi-live2d` がある場合は、代わりに `manga-prompt-kit` 直下から次の手順で起動できます。スクリプトが隣の `koyomi-live2d` 内のモデルを参照します。

```bash
cd live2d/koyomi/development/v70-single-left-eyelid/viewer-sync
bash start-viewer.sh "/path/to/narration.wav"
```

実行モデル7件に不足がある場合や、モデルまたはViewer付属のBasicPlayerのSHA-256が試験時の値と異なる場合は起動前に停止します。音声はモデルの一時コピーに関連付け、起動順の補正は今回起動したViewerのメモリ上だけで行います。Viewer本体や設定、元のモデルは変更しません。

#### 再生と補正の確認

起動時に表示された `Viewer test folder` 内の `agent.log` で、`AudioStartup agent loaded` は補正プログラムの読み込みを示します。Viewerで `motions → SmileBlinkCheck → smile-blink-check.motion3.json` を選び、音声欄に `narration.wav` が表示されたら「再生」を押します。

再生後に `BasicPlayer: PLAYING set before starting audio worker` が記録されれば、起動順の補正が適用されています。同期の精度は録画で別途測定します。確認後はViewerを閉じてから、その起動時に表示された一時フォルダーだけを削除できます。

### 起動順と測定結果

Viewer 5.3.05の音声スレッドが再生状態の確定より先に動くと、最大1秒の待機に入る経路を確認しました。試験では音声出力を開始し、再生状態を確定してから音声スレッドを起動しました。音声に対する口の遅れは独立した2回の試験で約0.056秒と約0.036秒でした。標準版で見られた途中の約0.33秒の増加は再現しませんでしたが、その増加の発生箇所は個別に特定できていません。確認動画には2回目のViewer実録画を使用し、映像と音声の間の時間補正や音声差し替えは行っていません。

[音声付き動画の出典と利用条件](../../VOICE.md)

## 固定版の音声同期の修正前の記録を照合する

標準Viewerでの[修正前の録画](preview/viewer-v70-audio-check.mp4)と[測定記録](viewer-sync-check.json)の計2件を照合します。[固定版 `4ccb142`](https://github.com/tyamada/koyomi-live2d/tree/4ccb142e614e88d186bb8a478864b0af7d8d6ba8) を展開し、ルートで次のコマンドを実行してください。Python 3が必要です。

個別に取得する場合は、作業フォルダー直下に[固定版の SHA256SUMS](https://raw.githubusercontent.com/tyamada/koyomi-live2d/4ccb142e614e88d186bb8a478864b0af7d8d6ba8/SHA256SUMS) を保存し、対象ファイルを `development/v70-single-left-eyelid/` 以下に元の階層のまま置きます。この場合は作業フォルダー直下で実行します。現行版の照合表とは内容が異なります。

```sh
python3 - <<'PY'
from hashlib import sha256
from pathlib import Path

folder = Path("development/v70-single-left-eyelid")
files = '''preview/viewer-v70-audio-check.mp4
viewer-sync-check.json'''.splitlines()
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

最初に照合表自体を検証します。続いて各ファイルに `OK` が表示され、合計2件になれば一致です。

## CMO3編集原本の復元

制作記録として、個人パスを除去した [`koyomi-v70.cmo3`](koyomi-v70.cmo3) を同梱しています。[旧公開元の修正版](https://github.com/tyamada/manga-prompt-kit/blob/86d9735a1e6e85aa87d17e59d0f000fbb2180c3a/live2d/koyomi/development/v70-single-left-eyelid/koyomi-v70.cmo3)と同一のファイルです。

- 同梱場所（リポジトリ直下からの相対パス）　`development/v70-single-left-eyelid/koyomi-v70.cmo3`
- SHA-256　`292f5bd61be674372b72a5810c7959b790c9733a1e3a3f7d0b5ccd8f71abb978`

上記のSHA-256と一致することを確認し、作業用コピーをCubism Editorで開きます。

個人パスと一時フォルダーへの参照を相対パスに変更しました。埋め込みPNG 638枚はすべて変更前と同一です。[外部PSDの対応表](../../README.md#psd-references)を参照してください。

**外部PSDの確認範囲**　13件の参照のうち、01〜09は制作時のPSDと新公開元のファイルのSHA-256が一致しました。残る4件は同一の素材を用意できていません。10の `right60-rig-parts.psd` は08と同名でも内容が異なるため、08で代用しないでください。11・12の胴体（v56・v57）と13の頭部（v62）は元の参照先にファイルがなく、同一性を確認できません。外部PSDの自動接続と再インポート後の表示は未検証です。

**2026年12月30日の確認**　Mac版 Cubism Editor 5.3.05 FREEで、修正前、修正版、修正版を閉じて開き直した後の初期表示を比較しました。キャンバスの同じ領域（1650 × 1210画素）で差は0画素でした。原画参照の自動復旧は修正前後とも0件でした。全モーションや外部PSDの再インポートは試していません。

**保存と再出力**　ワープデフォーマの分割数がFREE版の上限（9×9）を超え、保存とMOC3書き出しはキャンセルされました。**Editorで保存した後の再読み込み・再出力は未検証です。** 上記の開き直しでは、同梱した修正版をそのまま開きました。

**半透明部分の色差**　CMO3内の2048 × 2048画素の画像と[配布用テクスチャ](runtime/koyomi-v70.2048/texture_00.png)を比較しました。アルファ値と完全不透明部分のRGBは一致しました。半透明部分では23,430画素でRGBが異なり、黒背景に8ビットで合成すると14,262画素に最大8階調の差が出ました。これはパス修正前からある画像間の差で、原因は未特定です。配布用テクスチャは変更していません。
