# 採用音声Iを自分の環境で再生成する

配布モデルとZIPにWAVは含まれていません。音声付きの動きを確認するには、[左右連続](../preview/showcase-30s.mp4)または[左斜め](../preview/showcase-l45-30s.mp4)の30秒動画をご覧ください。

**音声：VOICEVOX:春日部つむぎ（ノーマル／採用音声I）**。単体音声はCC BY 4.0の対象外です。[音声の利用条件](../VOICE.md)とVOICEVOXおよび春日部つむぎの公式規約を確認してください。生成したWAVは公開用フォルダーに登録しないでください。

## 音声を生成する

[台本](script.txt)と[採用音声Iの調声JSON](self-introduction.audio-query.json)を使用します。JSONはローカルのVOICEVOXエンジンに渡す合成用クエリです。VOICEVOX Editorのプロジェクト（vvproj）としては開けません。

1. 春日部つむぎのノーマル（話者ID 8）を使えるVOICEVOXエンジンを起動します。
2. ローカルエンジンの `/synthesis?speaker=8&enable_interrogative_upspeak=true` に、調声JSONの内容をリクエスト本文として送信します（POST、`Content-Type: application/json`）。
3. 応答の音声を `self-introduction.wav` として保存します。

採用時は話速1.05、音高+0.02、VOICEVOXエンジン0.26.1、音源0.16.1で、44,100 Hz、398,429サンプル（約9.034671秒）でした。エンジンや音源の版によって音声や長さが変わることがあります。

## 通常版v38の作業用コピーに音声を追加する

1. [通常版v38の実行モデル一式](../runtime/)を取得し、公開用フォルダーの外に `runtime/` 以下の構成を保った作業用コピーを作ります。以下のパスは作業フォルダー直下を基準にしています。
2. コピーの `runtime/` に `sounds/` フォルダーを作り、生成した音声を `runtime/sounds/self-introduction.wav` に置きます。
3. コピーの [`runtime/koyomi.model3.json`](../runtime/koyomi.model3.json) を開き、左右連続なら `FileReferences.Motions.ShowcaseBoth[0]`、左斜めなら `FileReferences.Motions.ShowcaseL45[0]` のオブジェクトに `"Sound": "sounds/self-introduction.wav"` を追加します。両方で再生する場合は、それぞれに追加します。
4. Cubism Viewerでコピーのモデルを開き、設定したモーションを再生します。口の動きは採用音声Iの発音時間に合わせてあるため、再生成した音声や別の音声で同期を確認してください。

左右連続の設定例です。`Sound` のパスはモデル設定ファイルのある `runtime/` からの相対パスです。

```json
{
  "File": "motions/showcase-both.motion3.json",
  "FadeInTime": 0,
  "FadeOutTime": 0,
  "Sound": "sounds/self-introduction.wav"
}
```
