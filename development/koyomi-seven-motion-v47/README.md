# 小坂こよみ　素体の7動作 試作 v47

[右手首の奥行き](depth47.csv) ／ [頂点・8方向](apex47.csv) ／ [割り込み117条件の比較](comparison47.csv) ／ [合成176条件](regression47.csv)

## 説明の右手首

合成時に説明の比率が100%になった12,330時点でv43と比較しました。単独動作とは別の計測です。

| 絶対差 | v46 | v47 |
|---|---:|---:|
| 最大 | 2.33925 px | 2.32804 px |
| 平均 | 0.21474 px | 0.11583 px |
| 1e-8 px未満の時点数 | 8,358 | 10,247 |

[高さ](height47.csv)は全時点で一致し、奥行きの差が1e-8 pxを超えて増えた時点はありません。開始から200更新の頂点84回は3軸とも1e-8 px未満です。最大差は154更新目で、302更新目の戻りは1.35009 pxから1.11171 pxになりました。

右手首の横・縦の軌道は保ち、奥行きだけを調整しました。[移動の上限の計算](bound47.csv)では、条件0・5で共通の補正を使い、154・155更新の両方でv43に一致させる場合を調べました。両時点で必要な補正は20.34150 pxで、その間の補正量の変化は0になります。各更新の速度と速度変化量の上限から、横・縦の移動分を除き、奥行き方向に使える量を前後から積算すると、154更新目までに加えられる量は最大12.90534 pxです。そこで154更新目以降も補正を続けています。この上限は横・縦の軌道と共通曲線を固定した場合に限ります。

## 割り込み

[追加117条件](transitions47.csv)は13時点の前後を含む39時点で、あいさつ・説明・お礼をそれぞれ指示しました。指示の更新を含め310更新後までを比較しました。差の許容値は1e-9です。

| v45の同じ条件を上回った件数 | v46 | v47 |
|---|---:|---:|
| 右手首の最大移動量 | 97 | 17 |
| 右手首の最大速度変化量 | 110 | 23 |

- 移動量の残り17件中14件は指示時点ですでに上限を超え、3件は指示の4〜7更新後に最大となります。速度変化量の残り23件はすべて説明を再指定した156〜168更新後です。旧指示の影響が消えた後の、次の説明の入りにあたります。
- v45比で新たに超過した条件はありません。v46比では移動量が6件、速度変化量が1件増えました。全体の最大は移動量1.58763 px/更新、速度変化量0.052364 px/更新²です。追加117条件の説明100%時の奥行き最大差は20.22068 pxから4.40060 pxになりました。追加試験は荷重・表示面の全区間検査とは分けています。
- [通常の割り込み検査](switch47.csv)は793入力中、同じ動作の再指定4件を除く789件が次の更新で反応し、154更新（120 Hzで約1.283秒）で旧指示の影響が消えました。153更新目の位置・回転差の最大値は0.001011から0.009158に増えています。

## 実装と検証範囲

採寸値から姿勢と形状を生成し、過去のボーン・リグ・パーツは読み込みません。[制御値](control47.json)の steps と pulse が説明の継続時の奥行き、knots と release が指示切り替え時の補正です。説明が続いた長さから隣り合う曲線を線形補間します。説明の再指定では[再指定用の補正](renewal47.json)を加え、短い間隔の指示は弱めます。各曲線は次の更新から153更新で終了します。前腕の移動による荷重変化は肩と頭の奥行きで抑えます。

- 従来の176条件でv42〜v46の各版と照合し、足圧中心の余裕・必要摩擦係数・手首の移動量と速度変化量・左足荷重の最小値と最大値と最大変化量・最小鉛直荷重の8項目で悪化は0件。最小余裕12.09516 px、最大必要摩擦係数0.01041268。荷重は近似質量に基づく推定値です。
- 足首・足裏を固定し、身体157,740区間、表示面39,435区間で交差・反転・接続不良の検出は0件。[11画角](views47.csv)でも代表例を検査しました。再指定補正の追加前後で176条件の全サンプルと11画角の入力が同一であることを照合しました。[単独動作](singles47.csv)は共通姿勢と8方向の34,263時点でv46と一致しました。調整にも使った入力による検査で、未知の入力に対する保証はありません。
- [Macの高負荷試験](timing47.csv)5回、計12,235更新は開始・完了の8.333 ms超過0件。[再生試験](port47.json)488更新も超過0件。並行処理の最低値は表示面5,660区間、姿勢6,345,600更新でした。v46は5,421区間、7,949,400更新です。実行中の他の計算によって処理量が変わります。CubismとVTube Studioの実機検証は含みません。

## 再現

Macの作業用コピーでNode.jsとヘッダー、Clang、Python、NumPy、manifold3dを使用します。v43・v45・v46は検証専用の比較対象です。

```sh
set -e
sh build42.sh
python3 full.py
for i in 0 1 2 3; do node continuity47.cjs "$i" > "cont$i"; done
for a in base 0 45 90 135 160 165 180 225 270 315; do node sample47.cjs "$a"; done
python3 direct.py base 0 45 90 135 160 165 180 225 270 315
node around47.cjs
node compare.cjs ../koyomi-seven-motion-v46/runtime46.cjs > singles47.csv
node apex47.cjs ../koyomi-seven-motion-v43/runtime43.cjs ../koyomi-seven-motion-v46/runtime46.cjs > apex47.csv
node depth47.cjs ../koyomi-seven-motion-v43/runtime43.cjs ../koyomi-seven-motion-v46/runtime46.cjs > depth47.csv
node transitions47.cjs > transitions47.csv
node auditTransitions47.cjs ../koyomi-seven-motion-v43/runtime43.cjs ../koyomi-seven-motion-v45/runtime45.cjs ../koyomi-seven-motion-v46/runtime46.cjs ../koyomi-seven-motion-v46/baseline46.csv ../koyomi-seven-motion-v46/transitions46.csv > comparison47.csv
node bound47.cjs ../koyomi-seven-motion-v46/regression46.csv ../koyomi-seven-motion-v46/baseline46.csv > bound47.csv
python3 summarize47.py ../koyomi-seven-motion-v46/regression46.csv
python3 test47.py cadence 1 2 3 4 5 player
python3 summarize47.py timing
```

© こまいろ日和／校内くらし試作部。独自の制作資料は権利を有する範囲で [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)。
