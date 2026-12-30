# 小坂こよみ VTube Studio用 v5 全身・右腕3ポーズ

全身開発版v4（`4e13dba4aa6b54331985a2040957350423e10e52`）を基準に、小さなガッツポーズ、ひらめきの指立て、挨拶の手振りを追加しました。腕を上げるときは袖・手と脇の補正を同時に切り替えます。通常姿勢ではv4のテクスチャとメッシュを使います。

- [VTube Studio用 改訂版ZIP](koyomi-vts-v5-full-body-gestures-sdk50-migration-r1.zip)
- [モデル入口](koyomi-vts-v5-full-body-gestures/koyomi-vts-v5-full-body-gestures.model3.json) ・ [Cubism編集原本（CMO3）](koyomi-vts-v5.cmo3) ・ [配置済み作画PSD](source/koyomi-v5-gesture-parts.psd)

## 編集原本を開く前に

原本を保管し、コピーをCubism Editorで開いてください。原本のSHA-256は[照合表](../../SHA256SUMS)で確認できます。

- **読み込み時の自動復旧**　Mac版Cubism Editor 5.3.05 FREE版でコピーを開くと、右腕の手振り・指立て・こぶしと、腕を上げたときの胴体の計4件で原画参照が自動復旧されました。右目の笑顔（`ParamEyeRSmile`）と体の傾き（`ParamBodyAngleZ`）のパラメータ階層も復旧されました。
- **制作素材一式は含まれません**　右腕の3ポーズと胴体の配置済みPSDを収録しています。制作時にv56からv57へ差し替えた胴体PSDや、v62の頭部PSDは同梱していません。

個人パスと一時フォルダーへの参照を相対パスに変更しました。埋め込みPNG 648枚はすべて変更前と同一です。[外部PSDの対応表](../../README.md#psd-references)を参照してください。

**2026年12月30日の確認**　Mac版 Cubism Editor 5.3.05 FREEで、修正前、修正版、修正版を閉じて開き直した後の初期表示を比較しました。キャンバスの同じ領域（1650 × 1210画素）で差は0画素でした。原画参照の自動復旧は修正前後とも4件で、対象も一致しました。全モーションや外部PSDの再インポートは試していません。

**保存と再出力**　テクスチャが1枚を超えるため、FREE版が保存とMOC3書き出しをキャンセルしました。Editorで保存したファイルの再読み込みと再出力結果の照合は未検証です。モデルの構造は維持しています。

## 導入と操作

ZIPを展開し、`koyomi-vts-v5-full-body-gestures` をVTube Studioの `Live2DModels` にコピーして選びます。MacではVTube Studioを前面にした状態で、キーボード上段の数字キーを使います。全身が見切れる場合はモデルを縮小します。

| キー | 演技 | 長さ |
| --- | --- | --- |
| 7 | 小さなガッツポーズ | 約1.2秒 |
| 8 | ひらめきの指立て | 約1.4秒 |
| 9 | 挨拶の手振り | 約1.8秒 |

腕はポーズ絵を切り替え、手振りの最中は手先側が揺れます。各モーションの末尾で通常姿勢に戻ります。袖の形の切り替えは段階式です。既存の6表情、顔・視線・口・呼吸、自己紹介モーションと髪揺れを引き継いでいます。腕の単独モーションが操作するのは下記の腕パラメータです。

| パラメータ | 既定値 | 使用値 |
| --- | ---: | --- |
| `ParamArmPoseR` | 0 | 0 通常、1 ガッツポーズ、2 指立て、3 手振り |
| `ParamArmRaisedR` | 0 | 0 通常、1 肩・脇を上げた腕に合わせる |
| `ParamArmWaveR` | 0 | −1〜+1、手振り中の手先の揺れ |

## 確認動画と計測

- [v4・v5比較](preview/koyomi-v4-v5-gestures-comparison.mp4) — 左v4、右v5。同じ全身画角で、0秒から通常、3秒台からガッツポーズ、6秒台から指立て、9秒台から手振りです。
- [採用音声I付き通し再生](preview/koyomi-v5-voice-i-gestures.mp4) — 約0.9秒で手振り、3.5秒で指立てと発話、6.7秒でガッツポーズを確認できます。開口カーブと音声は元の時間軸で使っています。
- [Cubism Core計測](verification.json) — 正面と顔X ±8°で、胴体の動き・呼吸と、両目・片目のまばたき・発話を重ねた288条件を確認しました。通常姿勢でv4と描画が一致し、腕の切り替えによる顔や靴の頂点移動を検出しませんでした。
- [Mac版VTube Studioのホットキー計測](vts-api.json) ・ [まばたきと6表情](vts-extra.json) — Steam版1.35.10で、数字キーと公式APIの両方から各ポーズを実行しました。カメラなしで、各ポーズでの発話・片目の閉眼と通常姿勢への復帰を確認しました。短い閉眼試験は9条件、実測の入力保持時間は約140〜159 msです。6表情を個別に呼び出し、閉眼・縦視線・開口の出力を記録しました。

確認動画はCubism Coreで描画しています。実カメラ・マイク追従、および採用音声IをVTube Studio内で直接鳴らしたときの遅延は未計測です。

## 利用条件

独自モデル・素材・映像・測定資料は、権利の存在と保有の範囲で [CC BY 4.0](koyomi-vts-v5-full-body-gestures/LICENSE.md) です。音声付き動画の **VOICEVOX:春日部つむぎ（ノーマル／採用音声I）** は適用対象外です。[VOICEVOX利用規約](https://voicevox.hiroshiba.jp/term/) ・ [春日部つむぎ公式規約](https://tsumugi-official.studio.site/rule)。ZIPには単体WAV・全画面録画を含めていません。

## 改訂版ZIPの照合

[旧配布版](https://github.com/tyamada/manga-prompt-kit/blob/3a568d0c6125bb6c2cb1d380d53bfb11c752becd/live2d/koyomi/development/vts-sdk50-v5-full-body-gestures/koyomi-vts-v5-full-body-gestures-sdk50.zip)のうち、同梱の `LICENSE.md` の参照先を更新しました。モデル・テクスチャ・モーションなど他のファイルは旧版と同一です。実機確認の記録は旧版のものです。

[照合ファイル](koyomi-vts-v5-full-body-gestures-sdk50-migration-r1.zip.sha256) をZIPと同じ場所に保存し、展開前に `shasum -a 256 -c koyomi-vts-v5-full-body-gestures-sdk50-migration-r1.zip.sha256` を実行してください。

- 改訂版のSHA-256　`bc8f985e1effa1f07df3a9c76af41008cd098882e641ce4813a681eeef27ced7`
- 旧版のSHA-256　`13f79c40ed44b5af65126f4f51cfafdf9b33d8167c80e76647d9a2e9881903db`
