# 小坂こよみ Live2D v53 奥側の目の調整

斜め横向きで奥側に見える目を、v52に対して90%の大きさに調整した開発版です。目のクリッピングとテクスチャ画像は維持しています。右80度までの連続変形と鼻先・顎から首の仕上げは開発中です。

- v53のCMO3はこのリポジトリに同梱していません。旧公開元から[編集原本 `koyomi-v53.cmo3`](https://github.com/tyamada/manga-prompt-kit/blob/bee7dd197edb40d625dd654450d966a3deffc21a/live2d/koyomi/development/v53-far-eye-study/source/koyomi-v53.cmo3)を取得し、このREADMEと同じフォルダーを基準に `source/koyomi-v53.cmo3` へ復元してください。
  取得したファイルのSHA-256が `1c11959857f0804e76906d42d8c629593d541d7f7c01c74e3fb7d22efbc9f267` と一致することを確認し、作業用コピーをCubism Editorで開きます。
- [実行用フォルダー](runtime/)の全13件を、サブフォルダーの構成を保ったまま取得します。Cubism Viewerで [`runtime/koyomi-v53.model3.json`](runtime/koyomi-v53.model3.json) を開きます。
- [採用音声I付き確認動画](preview/study-voice-30s.mp4)と[無音版](preview/study-voice-30s-silent.mp4)
- [修正前後の比較](preview/far-eye-before-after.jpg)と[中間向きの6表情](preview/six-expressions.jpg)
- [まばたきとマスクの検証記録](verification/far-eye.json)と[口の動きと音声の同期記録](verification/video-sync.json)

Cubism Viewerで実行用モデルを開くと、モーションと6表情を確認できます。音声は確認動画で聴けます。Viewerでも音を出す場合は[採用音声Iの再生成手順](../../audio/README.md)を参照し、再生成したWAVをローカルのみに保存して、発話モーションの `Sound` にその相対パスを設定してください。

独自素材と動画の映像部分には、権利の存在と保有の範囲で[CC BY 4.0](LICENSE.md)を適用します。合成音声は適用範囲外です。[音声クレジットと利用条件](CREDITS.md)を確認してください。音声：VOICEVOX:春日部つむぎ。

[音声付き動画の出典と利用条件](../../VOICE.md)
