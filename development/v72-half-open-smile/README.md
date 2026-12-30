# 小坂こよみ v72 半目から閉眼までの左笑い目

[v71](../v71-left-eyelid-curve/README.md)を基準に、左の笑い目が半目でもまぶたと白目のクリッピングに効くようにしました。開きが小さくなるにつれてまぶたの変形量を減らし、閉眼付近ではv71と同じ一本の線につなぎます。既定値とパラメータ範囲は同じです。

[実行用モデル](runtime/koyomi-v72.model3.json) · [編集原本の復元](#cmo3編集原本の復元) · [音声付き比較動画](preview/koyomi-v71-v72-smile-comparison.mp4) · [静止画比較](preview/comparison.jpg) · [測定結果](verification.json)

[実行用フォルダー](runtime/)の全7件を、テクスチャのサブフォルダーも含めて同じ構成で取得します。Cubism Viewerで `runtime/koyomi-v72.model3.json` を開きます。呼吸だけを確認するには `Breathing`、左目の動きとまばたきを確認するには `SmileBlinkCheck` を再生します。

Cubism Coreで正面と顔X±8度を含む864通りを比較しました。開き0.45、笑い目0から1で、左のまぶた・白目の頂点は正面で最大約7.2 px（原画座標）動きました。v71の同条件では0 pxでした。変形の対象は左の上下まぶたと白目のメッシュです。閉眼時の一本線、左右の虹彩と瞳孔、右目、口、呼吸、体の傾きは照合した条件で維持されています。

比較動画では同じ画角・音声・開口カーブを使用し、正面、顔X −8度、＋8度の順で、半目から閉眼へまばたきする様子を並べています。左がv71、右がv72です。Cubism Coreで描画しました。Cubism Viewerでのv72の再生・音声同期は未検証です。

独自素材と動画の映像には、権利の存在と保有の範囲で [CC BY 4.0](../../LICENSE.md) を適用します。比較動画の音声は **VOICEVOX:春日部つむぎ**（ノーマル）で、CC BY 4.0の対象外です。

[音声付き動画の出典と利用条件](../../VOICE.md)

## CMO3編集原本の復元

v72の編集原本は別途取得します。旧公開元の固定版から [`koyomi-v72.cmo3`](https://github.com/tyamada/manga-prompt-kit/blob/d6999fdacf27b9a398b18c4b18f5556c2ebe804e/live2d/koyomi/development/v72-half-open-smile/koyomi-v72.cmo3) をダウンロードし、このREADMEと同じフォルダーに保存してください。

- 復元先（リポジトリ直下からの相対パス）　`development/v72-half-open-smile/koyomi-v72.cmo3`
- SHA-256　`298874546da32ea5ff9b601c1092abe455873cb5ea39f7c8c231f4ee49684880`

取得したファイルのSHA-256が一致することを確認し、作業用コピーをCubism Editorで開きます。
