# 小坂こよみ　素体の7動作 試作 v48

[説明の奥行き](depth48.csv) ／ [追加117条件](comparison48.csv) ／ [切り替え](switch48.csv) ／ [合成176条件](regression48.csv) ／ [並行処理](timing48.csv)

## 右手首の軌道

説明の合成比率が100%の12,330時点で、v43の奥行きとの差を調べました。[高さ](height48.csv)を保ち、奥行き差が1e-8 pxを超えて悪化した時点はありません。最大差は154更新目に残っています。

| v43との絶対差 | v47 | v48 |
|---|---:|---:|
| 最大 | 2.32804 px | 2.24945 px |
| 平均 | 0.11583 px | 0.10106 px |
| 戻りの302更新目の最大 | 1.11171 px | 1.07096 px |

[制御値](control48.json)で説明の入りと戻りを別々に調整し、左右の重心移動との開始時差を使って105・255更新目から補正を加えます。切り替え時は説明の継続時間に応じて残りの動きを補い、[再指定](renewal48.json)で前腕が落ち込むのを抑えます。連続入力では指示の間隔に応じて補正します。未来の指示は参照しません。採寸値から姿勢と形状を計算し、以前のボーン・リグ・パーツを読み込みません。

[下限の試算](limits48.csv)では条件0・5に限り、横位置と高さを固定して、奥行きに共通の補正を加えました。v47の各条件の最大移動量・最大速度変化量を守ると、154〜302更新目の最大差の下限は約0.408 pxです。目標を超えない制約も加えると約0.741 pxです。他の条件や荷重を省いた計算で、実装の最適性や別の軌道の限界は示していません。

## 割り込みと検証範囲

[39時点×3指示](transitions48.csv)で、指示時点から310更新後までを比較しました。v45の同一条件を1e-9超上回る件数は移動量が17件から0件、速度変化量が23件から0件になりました。v47に対しても両方0件です。追加試験での説明の奥行きの最大差は4.40060 pxから3.79978 pxになりました。追加試験は手首の軌道、身体の隙間、切り替え完了を調べたもので、以下の全身検査とは範囲が異なります。

- 176条件で受け付けた793件の指示すべてで、次の更新から姿勢が変化しました。指示直前と指示時点に飛びはなく、最後の指示だけを与えた姿勢との最大差は153更新目で0.009158から0.001011に縮まり、154更新目（約1.283秒）以降は0です。
- 足の位置を固定し、従来の176条件でv42〜v47の各版と比較しました。左右の荷重配分を示す左足荷重の最小・最大・最大変化量、最小鉛直荷重、足圧中心の余裕、必要摩擦係数、右手首の移動量と速度変化量で悪化は0件です。最小余裕12.11427 px、最大必要摩擦係数0.010413。荷重は近似質量を用いた推定値です。
- 身体157,740区間、表示面39,435区間で交差・反転・接続不良の検出は0件です。[11画角](views48.csv)でも代表例を検査しました。[単独7動作](singles48.csv)は共通姿勢と8方向の34,263時点でv47と一致しました。調整に用いた入力を含み、未知の入力やCubism・VTube Studioでの動作は未検証です。

## Macでの並行処理

姿勢計算4本では入力を時刻別に整理し、整数時刻での表情の強さと1更新内で繰り返す三角関数の値を先に計算します。姿勢そのものは毎回計算します。表示面の検査6本を並行し、左右の部位名の組み立てと指の配列展開を省きました。[utility優先度](trial-utility.csv)と[従来のバックグラウンド優先度](trial-background.csv)では姿勢計算の処理量に偏りがありました。後者から部位名と配列の最適化を適用しています。[10本とも通常優先度](trial-normal.csv)では反復する入力の区間端の頂点を事前計算しており、表示面の処理量は同一負荷で比較できません。最終試験ではv47と同様に毎回頂点生成と三角形の連続交差・接続検査を行い、姿勢計算4本のうち1本だけバックグラウンド、残りの3本と表示面6本を通常優先度にしました。最適化の前後で176条件の全身形状と推定荷重、11画角の形状、単独7動作と117条件の検査値が一致しています。

5回計12,235更新と[再生試験](port48.json)488更新で、開始・完了の8.333 ms超過は0件です。姿勢計算の最低値は10,790,400更新、表示面は4,956区間です。v47は6,345,600更新・5,660区間、v46は7,949,400更新・5,421区間でした。表示面の最低値はv47より約12.4%低下しています。姿勢計算は4本の合計です。[2回目の内訳](work48-2.json)ではバックグラウンドの1本が1,800更新にとどまり、均等には進んでいません。処理量は実行環境と同時に動く処理に依存します。

## 再現

Macの作業用コピーでNode.jsとヘッダー、Clang、Python、NumPy、SciPy、manifold3dを使用します。v43・v45・v46・v47は検証専用の比較対象です。

```sh
set -e
sh build42.sh
python3 full.py
for i in 0 1 2 3; do node continuity48.cjs "$i" > "cont$i"; done
for a in base 0 45 90 135 160 165 180 225 270 315; do node sample48.cjs "$a"; done
python3 direct.py base 0 45 90 135 160 165 180 225 270 315
node around48.cjs
node compare.cjs ../koyomi-seven-motion-v47/runtime47.cjs > singles48.csv
node apex48.cjs ../koyomi-seven-motion-v43/runtime43.cjs ../koyomi-seven-motion-v47/runtime47.cjs > apex48.csv
node depth48.cjs ../koyomi-seven-motion-v43/runtime43.cjs ../koyomi-seven-motion-v47/runtime47.cjs > depth48.csv
node transitions48.cjs > transitions48.csv
node auditTransitions48.cjs ../koyomi-seven-motion-v43/runtime43.cjs ../koyomi-seven-motion-v45/runtime45.cjs ../koyomi-seven-motion-v47/runtime47.cjs ../koyomi-seven-motion-v46/baseline46.csv ../koyomi-seven-motion-v47/transitions47.csv > comparison48.csv
node bounds48.cjs ../koyomi-seven-motion-v43/runtime43.cjs ../koyomi-seven-motion-v47/regression47.csv > bounds48.csv
python3 limits48.py > limits48.csv
python3 summarize48.py ../koyomi-seven-motion-v47/regression47.csv
python3 test48.py cadence 1 2 3 4 5 player
python3 summarize48.py timing
```

© こまいろ日和／校内くらし試作部。独自の制作資料は権利を有する範囲で [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)。
