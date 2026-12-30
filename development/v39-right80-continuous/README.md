# こよみ v39：右80度の開閉改善・開発版

**45度→80度の自然な移行は未完成です。** 通常配布は[v38](../../README.md)を維持します。

v38のモデルへ、v37の右80度素材から分割した13パーツを追加しました。目は虹彩を薄くする方式から、まぶたとマスクを動かして虹彩を隠す方式へ変更。口は上下の唇・口内・舌を分けて連続変形させ、開きかけで閉じ口の線が残らない構成にしました。顔の傾きにも追従します。

## 確認動画

- [右80度で音声・開閉を確認、後半に既存6表情](preview/right80-voice-30s.mp4)／[無音版](preview/right80-voice-30s-silent.mp4)
- [45度→80度の接続試行：二重輪郭が残る](preview/right80-turn-refined-30s.mp4)／[無音版](preview/right80-turn-refined-30s-silent.mp4)
- [開眼・半眼・閉眼と口の途中形状](preview/blink-mouth-states.jpg)
- [6表情](preview/right80-turn-refined-six-expressions.jpg)／[接続の未解決フレーム](preview/transition-known-issue.jpg)

音声：VOICEVOX:春日部つむぎ。採用音声Iの元データは変更していません。収録映像と音声を同じ時間だけ切り出し、音声単独の時間補正は行っていません。元音声との録音相関は約0.994です。この数値は口との遅延測定ではありません。

## 編集と実行

[実行用フォルダー](runtime/)の全29件を、サブフォルダーの構成を保ったまま取得します。Cubism Viewerで [`runtime/koyomi.model3.json`](runtime/koyomi.model3.json) を開きます。

`source/koyomi-v39.cmo3` はCubism編集原本、`source/right80/` は右80度用の追加PSD・PNG等です。基礎の正面PSDは[通常配布の原画](../../source/koyomi-v38.psd)を参照します。追加素材のPSDだけで全モデル原画を置換しないでください。

右80度の素材を編集するときは、[追加PSD](source/right80/right80-continuous-add.psd)と[パーツの配置記録](source/right80/parts.json)を合わせて参照してください。

`ParamProfileR45=1` を保持し、`ParamProfileR80` を0→1へ動かすと、45度→右80度の試行を確認できます。まばたきは `ParamEyeROpen`、口開閉は `ParamMouthOpenY`。`Right80States` は開閉の低速確認、`Right80Voice` は80度を保持した音声想定、`Right80Turn` は未完成の移行確認です。配布データにWAVとSound参照は含みません。音声再生成と再生設定は[採用音声Iの案内](../../audio/README.md)を参照してください。

## PSDの再インポート

同梱の[編集原本 `source/koyomi-v39.cmo3`](source/koyomi-v39.cmo3)を複製し、作業用コピーを開きます。この版のREADMEを基準に [`source/right80/right80-continuous-add.psd`](source/right80/right80-continuous-add.psd) を同じ相対位置に保存し、Cubism Editorで既存の原画 `right80-continuous-add.psd` を選んで差し替えてください。

### 原画を差し替えたときの確認結果

[旧公開元の原本](https://github.com/tyamada/manga-prompt-kit/blob/b83cc52fc0656a5d9e95ed630fb8f969228c7ae8/live2d/koyomi/development/v39-right80-continuous/source/koyomi-v39.cmo3)と同じCMO3を収録しています。2026年12月30日にMac版 Cubism Editor 5.3.05 FREEで、PSDごとに別の作業用コピーを使いました。

- [`right80-continuous-add.psd`](source/right80/right80-continuous-add.psd) の13層すべてでIDと層名が一致し、保存時の内部チェックと、閉じた後の再読み込みに成功しました。未変更のコピーとの表示差がありました。旧公開元のPSDで同じ操作をした結果との差は確認範囲で0画素です。未変更時との差の原因は未特定です。

未使用原画を残して保存し、画面の共通領域（1088 × 1144画素）を比較しました。全モーション、非表示部分の全画素、実行モデルの再出力は検証範囲外です。

[再インポートの注意点と過去の確認範囲](../../README.md#旧編集原本にpsdを再インポートする)

## 残る問題

45度と80度は顔・髪の投影が異なり、中間角度で輪郭や目・口が二重に見えます。表示率の調整だけでは自然な接続にならず、55〜70度の形状・隠れ方を作り直す必要があります。右80度専用の6表情は未完成です。既存6表情は正面〜45度側で保持しています。正面〜45度の既存37描画パーツは検証条件下でv38と頂点差1e-6未満。既存の補完4パーツはアトラスの格納密度が65%になっており、完全な画素同一ではありません。

この版を安定版の置き換えや、自然な移行の完成確認として扱わないでください。[照合記録](verification/preservation.json)。

## 利用条件

独自モデル・編集素材・映像等は権利の存在と保有の範囲で **CC BY 4.0**。**合成音声は例外**で、VOICEVOXと春日部つむぎの規約に従います。[LICENSE.md](LICENSE.md)・[CREDITS.md](CREDITS.md)。単体WAV、全画面録画、アプリ・SDK本体は含めません。


後継の[v40](../v40-right80-switching/README.md)では、閉眼中の排他的な切り替え方式で確認モーションの二重輪郭を解消しています。全角度の連続モーフは今後の課題です。本ページはv39時点の記録です。

[音声付き動画の出典と利用条件](../../VOICE.md)
