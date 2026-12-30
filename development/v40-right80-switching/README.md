# こよみ v40：まばたき中に切り替える右80度モデル

v39で発生していた、45度側と右80度側が半透明で重なる二重輪郭を、**表示する側を一つに限定する方式**で解消しました。形状を動かすパラメータと表示の切り替えを分離し、閉眼中に切り替えます。**全角度を一続きに変形する連続モーフではありません。** 通常配布の[v38](../../README.md)は維持します。

v38の正面〜45度の顔立ち・採用音声I・既存6表情と、v39で改善した右80度のクリッピングによるまばたき・口の連続開閉を保持しています。

## 確認動画

- [45度→右80度の切り替え・音声・まばたき・口・後半の6表情](preview/right80-turn-30s.mp4)／[無音版](preview/right80-turn-30s-silent.mp4)
- [右80度を保持した音声同期確認・後半の既存6表情](preview/right80-voice-30s.mp4)／[無音版](preview/right80-voice-30s-silent.mp4)
- [4回の切り替え前後のフレーム](preview/transition-frames.jpg)／[6表情](preview/right80-turn-six-expressions.jpg)
- [v39から保持した開閉形状](preview/blink-mouth-states.jpg)

音声：**VOICEVOX:春日部つむぎ**（採用音声I）。音声付き動画では、映像と音声を同じ時間だけ切り出しており、音声単独の時間補正はありません。口内面積と動作曲線を合わせた測定では、音声に対する口の差は約12ms（30fps・面積測定の限界あり）、肩4領域の移動は0pxでした。[同期の測定](verification/video-sync.json)。

## 実行と編集

[実行用フォルダー](runtime/)の全30件を、サブフォルダーの構成を保ったまま取得します。Cubism Viewerで [`runtime/koyomi.model3.json`](runtime/koyomi.model3.json) を開きます。

`source/koyomi-v40.cmo3` がCubism編集原本です。`source/right80/` に右80度の追加PSD・PNG・SVGを含めています。基礎の正面PSDは[通常配布の原画](../../source/koyomi-v38.psd)を参照してください。

右80度の素材を編集するときは、[追加PSD](source/right80/right80-continuous-add.psd)と[パーツの配置記録](source/right80/parts.json)を合わせて参照してください。

Viewerでは `Right80Turn` の `showcase-r80.motion3.json` を再生すると移行を確認できます。`Right80Voice` は右80度の音声確認、`Right80States` は低速の開閉確認です。動画の後半には既存の6表情が入っています。右80度専用の6表情を新たに完成させた版ではありません。

配布物にWAVとSound参照は含みません。音声を再生成して自分の環境で組み合わせる場合は、[採用音声Iの案内](../../audio/README.md)を参照し、対象モーションへSoundを設定してください。

### PSDの再インポート

同梱の[編集原本 `source/koyomi-v40.cmo3`](source/koyomi-v40.cmo3)を複製し、作業用コピーを開きます。この版のREADMEを基準に [`source/right80/right80-continuous-add.psd`](source/right80/right80-continuous-add.psd) を同じ相対位置に保存し、Cubism Editorで既存の原画 `right80-continuous-add.psd` を選んで差し替えてください。

### 原画を差し替えたときの確認結果

[旧公開元の原本](https://github.com/tyamada/manga-prompt-kit/blob/b83cc52fc0656a5d9e95ed630fb8f969228c7ae8/live2d/koyomi/development/v40-right80-switching/source/koyomi-v40.cmo3)と同じCMO3を収録しています。2026年12月30日にMac版 Cubism Editor 5.3.05 FREEで、PSDごとに別の作業用コピーを使いました。

- [`right80-continuous-add.psd`](source/right80/right80-continuous-add.psd) の13層すべてでIDと層名が一致し、保存時の内部チェックと、閉じた後の再読み込みに成功しました。未変更のコピーとの表示差がありました。旧公開元のPSDで同じ操作をした結果との差は確認範囲で0画素です。未変更時との差の原因は未特定です。

未使用原画を残して保存し、画面の共通領域（1088 × 1144画素）を比較しました。全モーション、非表示部分の全画素、実行モデルの再出力は検証範囲外です。

[再インポートの注意点と過去の確認範囲](../../README.md#旧編集原本にpsdを再インポートする)

### 表示切り替えの条件

- `ParamProfileR45=1` と `ParamProfileR80` で右向きの形状を操作します。
- `ParamProfileR80Visible` は **0または1だけ**を設定します。0は従来側、1は右80度側です。0.5などの中間値にすると再び半透明で重なるため、スライダーによる連続補間やフェードに使わないでください。
- 同梱モーションは表示パラメータにステップ補間を使用し、フェードを0に設定しています。独自の実行環境でも、他のモーションを混ぜた後に0/1を直接設定し、切り替えは閉眼中に行ってください。[設定値](runtime/switching-guide.json)。
- 通常側の既定状態は `ParamProfileR80=0, ParamProfileR80Visible=0`、右80度の終点は `ParamProfileR45=1, ParamProfileR80=1, ParamProfileR80Visible=1` です。

## 確認範囲と今後

2本の確認モーションを各120Hz・3,601時点で照合し、従来側と右80度側の顔が同時に表示される状態・両方消える状態は0でした。[照合記録](verification/exclusive-timeline.json)。顔の既存37描画パーツはv38と頂点差1e-6未満、右80度の見える形状はv39と126通りの開閉・傾きで保持を確認。6表情JSON・髪物理JSON・口の動作曲線・採用音声Iも保持しました。[モデル保持の記録](verification/model-preservation.json)。

切り替え時には投影と口幅の変化が残ります。55〜70度の専用形状を作って全角度を連続変形させる作業、右80度専用6表情、全身・手・実際の顔追跡は今後の課題です。v39からの既存4補完パーツのアトラス密度65%は継続しています。

## 利用条件

独自モデル・編集素材・文書・検証記録・動画の映像部分は、権利の存在と保有の範囲で **CC BY 4.0**。**合成音声は例外**で、VOICEVOXと春日部つむぎの規約に従います。[利用条件](LICENSE.md)・[クレジット](CREDITS.md)。単体WAV・全画面録画・アプリやSDK本体は公開に含みません。


連続モーフに向けた次工程として、[v41の中間原画候補と仮分割PSD](../v41-intermediate-art/README.md)を保存しています。v41は原画準備版で、Cubismへの組み込みは未完了です。本v40の実行モデルは変更していません。

[音声付き動画の出典と利用条件](../../VOICE.md)
