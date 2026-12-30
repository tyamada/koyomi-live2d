# v45 横向きの鼻先側の輪郭調整

v44を基に、横向きの終点で肌の輪郭を作る4頂点を調整しました。45度とそこから少し進んだ位置までは同じ形を保ち、その先で少しずつ輪郭を変えます。右80度の顔としては鼻先が髪に隠れる部分があり、顎と首の形状調整、v42中間向きリグの統合が残っています。通常配布版はv38です。

- [採用音声Iと顔向き・開閉・6表情の確認動画](preview/study-turn-30s.mp4)
- [6表情の比較](preview/study-turn-six-expressions.jpg)
- v45のCMO3はこのリポジトリに同梱していません。旧公開元から[編集原本 `koyomi-v45.cmo3`](https://github.com/tyamada/manga-prompt-kit/blob/bee7dd197edb40d625dd654450d966a3deffc21a/live2d/koyomi/development/v45-nose-contour-study/source/koyomi-v45.cmo3)を取得し、このREADMEと同じフォルダーを基準に `source/koyomi-v45.cmo3` へ復元してください。
  取得したファイルのSHA-256が `c948531825a710d17c4b0f9e483a591bdc29a61ad20fec3f6dd5e2e38545a911` と一致することを確認し、作業用コピーをCubism Editorで開きます。
- [実行用フォルダー](runtime/)の全13件を、サブフォルダーの構成を保ったまま取得します。Cubism Viewerで [`runtime/koyomi.model3.json`](runtime/koyomi.model3.json) を開きます。

通常〜45度・開閉・6表情の頂点位置はv38との差が1e-6未満です。101段階の向きと3通りの開閉で、新たな表示面の反転は0件でした。口・目・表情のモーション、6表情設定、髪の物理設定はv44と同一です。[検証記録](verification/)

確認動画の音声は **VOICEVOX:春日部つむぎ**（採用音声I）です。音声と映像を同時に収録し、同じ位置で切り出しました。公開モデルでの音声の組み合わせ方は[採用音声Iの案内](../../audio/README.md)を参照してください。

独自モデル・編集素材・モーション・文書・映像部分には、権利の保有範囲でCC BY 4.0を適用します。合成音声は適用対象外で、VOICEVOXと春日部つむぎの利用条件に従います。[利用条件](LICENSE.md)・[クレジット](CREDITS.md)

[音声付き動画の出典と利用条件](../../VOICE.md)
