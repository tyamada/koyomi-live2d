# v22：毛束・横顔の作業データ

**未完成です。実行用モデルの更新ではありません。**

元の髪を固定領域1枚と可動候補6枚に分割し、[7層PSD](source/hair-seven-layers.psd)をCubismの別名CMO3へ追加しました。新規髪フォルダーは非表示、描画順600、親は「顔の傾き_肩固定」です。旧60_Hair_FrontとHair_Sway_v20は保持しています。両方を同時表示すると二重描画になります。

素材の正面再合成は元の髪と色・透明度が一致しています。動かした際の境界露出は未検証です。固定領域に残る毛先断片、根元と隠れ領域を仕上げてから、メッシュ・個別変形・位相差を設定します。

[分割したPNGと境界SVG](source/hair-parts/)・[正面再合成の検証記録](source-check.json)

`reference/profile-drawing-draft.png` は左右45度・80度を想定した**作画候補**です。顔立ちと途中角度・肩と首の接続を追加調整する資料で、既存モデルへの実装はまだありません。髪留めは本人の右側1個を基準にし、単純な左右反転で流用しません。

このPSDは頭部の髪だけの追加用で、全身PSDではありません。全体の[制作計画](../../guides/roadmap.md)を参照してください。独自部分は[CC BY 4.0](../../LICENSE.md)。

## PSDの再インポート

同梱の[編集原本 `source/koyomi-v22-work.cmo3`](source/koyomi-v22-work.cmo3)を複製し、作業用コピーを開きます。この版のREADMEを基準に [`source/hair-seven-layers.psd`](source/hair-seven-layers.psd) を同じ相対位置に保存し、Cubism Editorで既存の原画 `こよみ_毛束7枚_v22_追加用.psd` を選んで差し替えてください。

PSDのファイル名は英語のままにし、差し替え先には上記の日本語名を選びます。

### 原画を差し替えたときの確認結果

[旧公開元の原本](https://github.com/tyamada/manga-prompt-kit/blob/b83cc52fc0656a5d9e95ed630fb8f969228c7ae8/live2d/koyomi/development/v22-hair-profile/source/koyomi-v22-work.cmo3)と同じCMO3を収録しています。2026年12月30日にMac版 Cubism Editor 5.3.05 FREEで、PSDごとに別の作業用コピーを使いました。

- [`hair-seven-layers.psd`](source/hair-seven-layers.psd) の7層すべてでIDと層名が一致し、保存時の内部チェックと、閉じた後の再読み込みに成功しました。未変更のコピーとの表示差がありました。旧公開元のPSDで同じ操作をした結果との差は確認範囲で0画素です。未変更時との差の原因は未特定です。

未使用原画を残して保存し、画面の共通領域（1088 × 1144画素）を比較しました。全モーション、非表示部分の全画素、実行モデルの再出力は検証範囲外です。

[再インポートの注意点と過去の確認範囲](../../README.md#旧編集原本にpsdを再インポートする)
