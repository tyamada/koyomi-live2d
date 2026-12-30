# こよみ VTube Studio全身版 v27

v26（ローカルの基準コミット `3040aaa`）のMac版VTube Studio録画で8.657〜8.692秒に見えた右肘の段差を調整しました。曲げ方が近い[中間姿勢の全身立ち絵](reference/koyomi-fist-contour-between.png)から袖を切り出し、肩と袖口の絵を残して、各姿勢での肘の位置を個別にそろえました。27枚を独立したArtMeshとして配置し、各素材の表示中は形を固定しています。

同じ入力で比較すると、対象付近で隣り合う素材の肘の底の高さは、最大7原画pxから3原画pxの差に縮まりました。袖口と手首が重なる領域の画素をすべての姿勢で照合し、元の絵と一致することを確認しました。モーション、表情、物理設定はv26と同一です。

[同じ入力での比較](preview/v26-v27-same-input.jpg) · [袖の輪郭の測定](verification-elbow-cutout-edges.json) · [固定素材の切り替え検証](verification-cutout-runtime.json)

## Mac版VTube Studioの実機比較

冒頭の約0.19〜0.74秒は背景のみが映ります。録画時の状態を保っています。

MacのSteam版VTube Studioで採用音声I付きの紹介モーションを再生し、ウィンドウとアプリの音声を同時に録画しました。動画側で音声やフレームの時刻を補正せずに保存しています。実機の比較ではこぶしの画面上の位置をそろえ、対象の3コマでの肘の底の移動を確認しました。v26の8.657→8.675→8.692秒では3→2px、同じ姿勢のv27の8.703→8.722→8.740秒では2→2pxです。比較したコマでは袖口と手首の隙間は見当たりませんでした。

発話の3区間で測定した描画上の口の遅れは14〜20 msでした。実カメラや実マイクへの追従は今回の確認範囲外です。

[採用音声I付き実機動画](preview/koyomi-v27-vtube-studio-voice-i.mp4) · [v26とのコマ送り比較](preview/v26-v27-native-matched-frames.jpg) · [実機のコマと測定値](verification-native-elbow-comparison.json) · [音声同期の測定](verification-vts-voice-i.json)

## 編集原本を開く前に

[Cubism編集原本（CMO3）](koyomi-vts-v27.cmo3) はPSD参照を整理した版です。原本を保管し、コピーをCubism Editorで開いてください。原本のSHA-256は[照合表](../../SHA256SUMS)で確認できます。

- **読み込み時の自動復旧**　Mac版Cubism Editor 5.3.05 FREE版でコピーを開くと、原画参照171件が自動復旧されました。右目の笑顔（`ParamEyeRSmile`）と体の傾き（`ParamBodyAngleZ`）のパラメータ階層も復旧されました。
- **制作素材一式は含まれません**　[袖の切り出し画像27枚](source/cutouts/)と[中間姿勢の立ち絵](reference/koyomi-fist-contour-between.png)を収録しています。旧版の分割PSDや手の中間原画など、制作に使った素材の一部はこの配布物に含まれません。

個人パスと一時フォルダーへの参照を相対パスに変更しました。埋め込みPNG 1012枚はすべて変更前と同一です。[外部PSDの対応表](../../README.md#psd-references)を参照してください。

**2026年12月30日の確認**　Mac版 Cubism Editor 5.3.05 FREEで、修正前、修正版、修正版を閉じて開き直した後の初期表示を比較しました。キャンバスの同じ領域（1650 × 1210画素）で差は0画素でした。原画参照の自動復旧は修正前後とも171件で、対象も一致しました。全モーションや外部PSDの再インポートは試していません。

**保存と再出力**　テクスチャが1枚を超えるため、FREE版が保存とMOC3書き出しをキャンセルしました。Editorで保存したファイルの再読み込みと再出力結果の照合は未検証です。モデルの構造は維持しています。

## モデルと利用条件

[VTube Studio用 改訂版ZIP](koyomi-vts-v27-sleeve-elbow-continuity-sdk50-migration-r1.zip)を展開し、モデルフォルダーをVTube Studioの Live2DModels に入れてください。

[Cubism編集原本（CMO3）](koyomi-vts-v27.cmo3) · [VTube Studio用SDK 5.0モデル](koyomi-vts-v27-sleeve-elbow-continuity/koyomi-vts-v27-sleeve-elbow-continuity.model3.json)

独自の立ち絵、モデル、モーション、映像部分は権利の存在と保有の範囲で[CC BY 4.0](../../LICENSE.md)です。確認動画の合成音声は **VOICEVOX:春日部つむぎ（採用音声I）** です。音声には[モデル同梱の利用条件](koyomi-vts-v27-sleeve-elbow-continuity/LICENSE.md)に記載したVOICEVOXと春日部つむぎの規約が適用されます。

## 改訂版ZIPの照合

[旧配布版](https://github.com/tyamada/manga-prompt-kit/blob/3a568d0c6125bb6c2cb1d380d53bfb11c752becd/live2d/koyomi/development/vts-sdk50-v27-sleeve-elbow-continuity/koyomi-vts-v27-sleeve-elbow-continuity-sdk50.zip)のうち、同梱の `LICENSE.md` の参照先を更新しました。モデル・テクスチャ・モーションなど他のファイルは旧版と同一です。実機確認の記録は旧版のものです。

[照合ファイル](koyomi-vts-v27-sleeve-elbow-continuity-sdk50-migration-r1.zip.sha256) をZIPと同じ場所に保存し、展開前に `shasum -a 256 -c koyomi-vts-v27-sleeve-elbow-continuity-sdk50-migration-r1.zip.sha256` を実行してください。

- 改訂版のSHA-256　`49443ee28064650e2fc4515b0afa9d00bdb97a7c23510f8f975ea2b7b70550a3`
- 旧版のSHA-256　`f48bbd2aa9b8404bf3f758b79395282181972709b185f7ac851e0cbc45fe581d`

## 旧版の制作処理

袖の再生成には元モデル、切り出し画像、CubismとJavaの環境が必要です。 [復元手順と必要な素材](https://github.com/tyamada/manga-prompt-kit/blob/3a568d0c6125bb6c2cb1d380d53bfb11c752becd/live2d/koyomi-legacy.md#restore-koyomi-688)を確認し、以下の固定版を作業用コピーで使用してください。

[source/SleeveCutouts.java](https://github.com/tyamada/manga-prompt-kit/blob/3630f56434eb6263dd4e3f4d7d0e61261a67d394/live2d/koyomi/development/vts-sdk50-v27-sleeve-elbow-continuity/source/SleeveCutouts.java)
