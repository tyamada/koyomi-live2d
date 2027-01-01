# 小坂こよみ　素体の7動作 試作 v14

[原画補正の切り替え](compare.html) ／ [固定原点の7動作動画](mesh.mp4) ／ [回転とコマ送り](mesh.html) ／ [お礼270°の表示用OBJ](obj/thanks-060-fixed270.obj) ／ [関節の全座標](markers270.csv)

比較画面はお礼270°の最深姿勢F60から始まります。上の選択欄で「待機時の足首に原画を合わせる」と「原画の座標をそのまま使う」を切り替えられます。丸印は右肘・右膝・右足首、黄線はすねの軸です。動画では約7.47秒からお礼が始まり、約9.47秒で最深姿勢になります。

## 固定原点での比較

原画から再採寸して表示面を再生成しました。以前のボーン・リグ・パーツは取り込んでいません。方向ごとに待機時の原点を全7動作で使い、v13にあったお礼専用の全身移動を外しました。原画ファイル自体は変更していません。

270°での待機モデルの右足首は（161.481、480.250）、お礼の原画の右足首は（114.380、477.620）です。差を使い、お礼270°の比較座標に限って原画の全点に横+47.101 px、縦+2.630 pxを加算します。原画の各画素を比較するときは、補正後の画素中心でモデルの投影を評価します。拡大縮小や回転はありません。[ブラウザー検査](toggle.txt)で切り替え前後の素体の表示は全画素一致しました。

|お礼270°の判定|未補正|原画座標補正後|
|---|---:|---:|
|右足首の距離|47.175 px|0.001 px未満|
|右膝の距離|47.175 px|0.001 px未満|
|右肘の距離|47.172 px|0.004 px|
|輪郭一致率|14.07%|80.26%|
|全88図の平均一致率|78.95%|79.71%|

足首は位置合わせの基準なので、その補正後の位置差は独立した精度検査には使えません。原画の未補正の絶対差は残ります。すねの角度は垂直下向きから左へ2.63°で、原画とv13の投影に一致しました。補正後の[全88図](results.csv)の輪郭一致率はv13と同じです。ほかの87図は補正していません。

## 検査

- [お礼135コマ×8方向](projection.csv)で足底4点の移動0 px、[537時点](shin.csv)で右足首は待機位置に固定。接地Yは532 px、かかと間隔は51.94 px。
- [共通形状3,807時点](mesh-audit.csv)、[側面537時点](side-audit.csv)、[中間角度](angles.csv)で自己交差なし。お礼の手と胴・脚の最小間隔は1.40 px、左右脚は0.696 px。
- [重心と接地](checks.csv)、[推定荷重](load.csv)、物理計算用の座標はv13と一致。前後の支持余裕は最小9.059 px。荷重は部位ごとの仮定質量から推定しました。補助の方向別2D動画と足元の記録はv13と同一です。
- 検査時点間の連続衝突とCubism・VTube Studioでの動作は未検証です。

## 再現

開発版のv2、v4〜v13を隣接させ、Python 3、NumPy、SciPy、OpenCV、manifold3d 4.0.0、Node.js、C++17を使用します。原画から再採寸する場合はv4の作業コピーで measure.py を実行し、生成した anchors.js をこのフォルダーに置きます。共通の2D検査表には比較用の版名を残しています。Macでの手順は次のとおりです。

```sh
python3 fit.py
mkdir -p motions
node build.cjs
node surfaces.cjs
node test3d.cjs
python3 check3d.py
python3 verify.py
node points.cjs .
python3 sections.py
clang++ -O3 -std=c++17 -dynamiclib intersect.cpp -o scan.dylib
clang++ -O3 -std=c++17 -dynamiclib mask.cpp -o mask.dylib
python3 gaps.py
python3 compile_mesh.py
python3 pack.py
python3 validate_mesh.py
python3 stance.py
python3 gaps.py --side
python3 side_check.py
cp side270.obj obj/thanks-060-fixed270.obj
python3 projection.py
python3 compare.py
python3 angles.py
python3 audit14.py
python3 capture.py
```

動画生成はChromeとffmpegを使用します。compare.py は比較用に限りv13の検査表を読み、原画を埋め込んだ standalone.html も生成します。

© こまいろ日和／校内くらし試作部。独自原画と制作資料は権利を有する範囲で [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)。
