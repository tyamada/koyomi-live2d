# 小坂こよみ Live2D 音声付き紹介動画 v24

[紹介動画](koyomi-v24-introduction-voice-i.mp4)は15.7秒、1280×720、60 fpsです。『ためし部』の発案係・小坂こよみの全身と、表情や手元の拡大を並べました。日本語字幕を画面内に表示します。

| 時刻 | 内容 |
| --- | --- |
| 0.00〜9.55秒 | 春日部つむぎの採用音声Iで自己紹介。既存のまばたきと口パクに、手振り・指差し・ガッツポーズを重ねます。 |
| 9.65〜12.35秒 | 手のひらを返す説明の動き。 |
| 12.65〜14.75秒 | 前腕と手の描画順を直したv24のおじぎ。 |

[全身原画修正版v24](../README.md)（`2211796b132cb0fd81a9b266e74dfa9991908464`）をCubism Coreで描画しています。モーションファイルの曲線をそのまま再生し、採用音声Iと口パクを同じ時刻0秒から開始しました。音声に時間補正を加えていません。書き出し後の音声を3区間で原音と照合し、いずれも時間差は0 msでした。口の開閉入力と描画した口の高さの相関は、同じフレームで最大でした。[検証結果](verification.json)

## 制作環境で紹介動画を再生成する

[旧版の復元手順](https://github.com/tyamada/manga-prompt-kit/blob/3a568d0c6125bb6c2cb1d380d53bfb11c752becd/live2d/koyomi-legacy.md#restore-koyomi-688)で制作時の配置を確認してください。描画スクリプトは下記の固定版から取得し、採用音声Iの単体WAVは別途用意します。

[描画スクリプト render.py](https://github.com/tyamada/manga-prompt-kit/blob/b14f32b9d38d048f16059aa1b55303348662fe8b/live2d/koyomi/development/art-revision-v24/introduction/render.py) を制作環境の `development/art-revision-v24/introduction/` に置き、[v24の実行モデル](../runtime/koyomi-art-revision-v24/) を同じ版の `runtime/koyomi-art-revision-v24/` に配置します。macOSのヒラギノ角ゴシック、Python 3、NumPy、Pillow、FFmpeg、Cubism Coreを使います。制作時の `development/art-revision-v1/source/check_core.py` と採用音声Iの単体WAVは別途必要です。公開ファイルだけでは再生成できません。

旧公開元の `manga-prompt-kit/live2d/koyomi/` 以下にこの構成を復元し、`manga-prompt-kit` と同じ親フォルダーに `koyomi-live2d` を置くと、スクリプトはGitから[固定版の採用記録](https://github.com/tyamada/koyomi-live2d/blob/79a12364f3b2d14fdf6253e7085890a4f116deb3/verification/v38-adoption.json)を読みます。`render.py` があるフォルダーで、WAVと新しい出力先のパスを指定します。

```bash
python3 render.py "/path/to/approved-voice-i.wav" "/path/to/output"
```

別の場所で使う場合や固定版の履歴が手元にない場合は、上のリンクからJSONの原本をダウンロードし、次のように指定します。

```bash
python3 render.py "/path/to/approved-voice-i.wav" "/path/to/output" --adoption "/path/to/v38-adoption.json"
```

どちらの場合も、採用記録のSHA-256が `724b9cafb93c76222f6d1e56c83917313683f10d15060b18addfce034f1a49bb` と一致し、WAVのSHA-256が記録内の `wave_sha256` と一致した場合に描画を開始します。

## 利用条件と音声クレジット

© 2026 こまいろ日和／校内くらし試作部。映像部分には権利を有する範囲でCC BY 4.0を適用します。音声クレジットは **VOICEVOX:春日部つむぎ** です。音声はCC BY 4.0の適用範囲外で、音声提供元の規約が適用されます。[モデルと映像の利用条件](../runtime/koyomi-art-revision-v24/LICENSE.md) · [VOICEVOX利用規約](https://voicevox.hiroshiba.jp/term/) · [春日部つむぎ公式規約](https://tsumugi-official.studio.site/rule)

## 公開記録

2026-12-11 21:08 JST、Takuma Yamada Appsでの一般公開と、視聴ページでの再生を確認しました。説明欄に映像のCC BY 4.0適用範囲と音声の利用条件を記載しています。[YouTube](https://www.youtube.com/watch?v=9oYV-6olwFk)

同時刻に公開案内を確認しました。[@tyamada22の投稿](https://x.com/tyamada22/status/2131360432380412015)

> 【ためし部】小坂こよみのLive2D全身原画修正版v24を動画で紹介します。手振りや、深くおじぎしても両手が見えるようにした動きを収録しました。
> 音声：VOICEVOX:春日部つむぎ
> https://youtu.be/9oYV-6olwFk
> #ためし部 #Live2D
