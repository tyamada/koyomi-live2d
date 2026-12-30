# 小坂こよみ v68 表情と体の傾き

[v67](../v67-breathing/README.md)を基に、右の笑い目を個別に操作できるようにし、浅い笑顔で開口を少し狭めました。体の傾きは肩と胸元を中心に反映し、頭と首の上端は固定します。

## 再生と比較

`runtime` フォルダー全体を保存し、Cubism Viewerで[モデル](runtime/koyomi-v68.model3.json)を開いて `Breathing` を再生します。呼吸と表示設定はv69、テクスチャはv66、物理設定はv40の同一データをv68のファイル名で収録しました。編集用CMO3と単体音声は含みません。

[12秒の比較動画](preview/koyomi-v67-v68-comparison.mp4)では左がv67、右がv68です。同じ音声から同時刻の開口値を求めています。[正面と左右の斜め](preview/combination-check.jpg)・[右45度から80度](preview/profile-check.jpg)も比較できます。

[制作時の検証記録](verification.json)ではCubism Coreで360通りを確認し、体を傾けたときの頭部の頂点移動は0ピクセルでした。閉眼直前に左目の線が重なる場合があります。[v69](../v69-smile-blink/README.md)で表示時間を短縮しました。配信アプリでの再生は未検証です。

独自部分には権利を保有する範囲で[CC BY 4.0](../../LICENSE.md)を適用します。**VOICEVOX:春日部つむぎ**（ノーマル）の合成音声はCC BY 4.0の対象外です。[音声の出典と利用条件](../../VOICE.md)
