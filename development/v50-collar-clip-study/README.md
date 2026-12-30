# v50 中間向きの襟元マスク

v49のv42中間向きリグに、首の下側を徐々に透過させる反転マスクを追加しました。衣装側の首へなじませ、首を横切っていた線を目立ちにくくしています。襟の端には短い線が残ります。マスクの編集用素材はPSDで収録しています。

- [顔向きの往復・まばたき・口・6表情の音声付き動画](preview/study-turn-30s.mp4)
- [中間向き固定の音声付き動画](preview/study-voice-30s.mp4)
- Cubism編集原本
- [実行用フォルダー](runtime/)の全13件を、サブフォルダーの構成を保ったまま取得します。Cubism Viewerで [`runtime/koyomi.model3.json`](runtime/koyomi.model3.json) を開きます。
- [マスク素材](source/collar-clip.psd)・[検証記録](verification/)

## PSDの再インポート

同梱の[編集原本 `source/koyomi-v50.cmo3`](source/koyomi-v50.cmo3)を複製し、作業用コピーを開きます。この版のREADMEを基準に [`source/collar-clip.psd`](source/collar-clip.psd) を同じ相対位置に保存し、Cubism Editorで既存の原画 `collar-clip.psd` を選んで差し替えてください。

### 原画を差し替えたときの確認結果

[旧公開元の原本](https://github.com/tyamada/manga-prompt-kit/blob/b83cc52fc0656a5d9e95ed630fb8f969228c7ae8/live2d/koyomi/development/v50-collar-clip-study/source/koyomi-v50.cmo3)と同じCMO3を収録しています。2026年12月30日にMac版 Cubism Editor 5.3.05 FREEで、PSDごとに別の作業用コピーを使いました。

- [`collar-clip.psd`](source/collar-clip.psd) の1層すべてでIDと層名が一致し、保存時の内部チェックと、閉じた後の再読み込みに成功しました。未変更のコピーとの表示差がありました。旧公開元のPSDで同じ操作をした結果との差は確認範囲で0画素です。未変更時との差の原因は未特定です。

未使用原画を残して保存し、画面の共通領域（1088 × 1144画素）を比較しました。全モーション、非表示部分の全画素、実行モデルの再出力は検証範囲外です。

[再インポートの注意点と過去の確認範囲](../../README.md#旧編集原本にpsdを再インポートする)

## 動作の検証

101段階の向きと3通りの開閉で、既存パーツの形状と設定上の透明度はv49と一致しました。左右の目のマスク、前版の眉、モーションと6表情の設定を保持しています。動画後半の6表情は45度側で確認できます。二重輪郭、右80度の鼻先と顎・首、移植側の6表情の仕上げは制作中です。

音声は **VOICEVOX:春日部つむぎ**（採用音声I）です。Viewerを内蔵スピーカー経由で再生し、映像と音声を同じ時刻で切り出しました。動画側で音声の同期は補正していません。[採用音声Iの利用案内](../../audio/README.md)

独自モデル・編集素材・モーション・文書・映像部分は権利の保有範囲でCC BY 4.0です。合成音声は対象外で、VOICEVOXと春日部つむぎの利用条件に従います。単体WAVと全画面録画は公開物から除外しています。[利用条件](LICENSE.md)・[クレジット](CREDITS.md)

[音声付き動画の出典と利用条件](../../VOICE.md)
