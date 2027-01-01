# 小坂こよみ　素体の7動作 試作 v49

[説明の奥行き](depth49.csv) ／ [追加117条件](comparison49.csv) ／ [合成176条件](regression49.csv) ／ [並行処理](timing49.csv) ／ [4本の配分](balance49.csv)

## 待機姿勢と割り込み

[単独7動作の開始・終了](endpoints49.csv)は共通の待機姿勢です。共通座標と8方向の計63通りで、形状を構成する線分の両端と半径の差を比較しました。最大差は開始も終了も0です。

- あいさつ（約3.67秒）、説明（3.80秒）、お礼（約4.47秒）は腕や上体を使い、別の指示が入るとその時点の姿勢から切り替えます。
- 左右の重心移動（5秒）、顔の左右往復（約5.73秒）、口の開閉（5秒）、呼吸（4秒）は独立に合成できます。両足を固定したまま腰と膝で重心を移します。ある動作が終了しても、ほかの動作が続く間はその動きが残ります。

[切り替えの例](handover49.csv)では、あいさつ中とお礼中の200更新目に同じ説明を指示しました。右手首の3次元位置の差は指示時169.72 px、0.5秒後111.09 px、1秒後15.49 px、154更新後0 pxです。前の動作の影響が消えるとは、同じ条件で前の動作だけを変えても姿勢の差がなくなることです。新しい指示には次の更新から反応します。途中でまた指示した場合は最後の指示から数えます。

## 説明の右手首

以前のボーン・リグ・パーツを読み込まず、採寸値と動作仕様から形状を計算します。説明開始時の補正に加え、16更新後から重心移動との開始時差に応じて[奥行きの補正曲線](advance49.json)を補間します。割り込み時には説明の継続時間と次の指示で補正を切り替えます。頭と両肩の奥行きで前腕移動の影響を相殺し、手首の横位置と高さは変えません。

| 検査項目 | v48 | v49 |
|---|---:|---:|
| 合成中に説明の比率が100%の12,330時点でのv43との最大差 | 2.24945 px | 1.95000 px |
| 同じ時点の平均絶対差 | 0.10106 px | 0.04774 px |
| 追加117条件での最大差 | 3.79978 px | 2.64149 px |

最大差は154更新目に残ります。上の12,330時点で差が1e-8 pxを超えて悪化した時点はありません。[説明の頂点](height49.csv)の3軸差は1e-8 px未満です。追加117条件で移動量と速度変化量がv45またはv48を1e-9超上回った件数は各0件です。

[切り替え](switch49.csv)は176条件の793指示すべてで次の更新から応答し、153更新後の最大差0.001011、154更新後（約1.283秒）以降の差0を維持しました。足を固定し、v42〜v48と比較して左足の推定荷重の最小・最大・最大変化、最小鉛直荷重、足圧中心の余裕、必要摩擦係数、手首の最大移動量・速度変化量の悪化は0件（許容差1e-9）です。身体157,740区間と表示面39,435区間で交差・反転・接続不良の検出は0件でした。[11画角の代表例](views49.csv)と[単独7動作](singles49.csv)も確認しました。荷重は近似質量による推定です。調整に使った条件を含み、未知の入力やCubism・VTube Studioでの表示は未検証です。

## Macでの並行検査

毎回頂点を生成し、頂点や辺を共有する三角形は区間全体で分離を証明できる場合に限り詳細な検査を省きます。判定できない場合は従来の検査に戻ります。全身検査は従来方式で行い、並行検査に用いる6条件について[両方式を全区間で照合](cross49.csv)しました。姿勢計算4本と表示面検査6本を通常優先度で実行し、姿勢計算は全員が同じ入力順で準備してから各自の開始位置に移ります。準備中の計算は集計しません。

| 5回の最低値 | v47 | v48 | v49 |
|---|---:|---:|---:|
| 表示面の検査区間数 | 5,660 | 4,956 | 7,324 |
| 並行する姿勢計算4本の合計更新数 | 6,345,600 | 10,790,400 | 14,147,400 |
| 同一回の最少更新数÷最多更新数 | — | 0.049% | 97.818% |

5回計12,235更新と[再生試験](port49.json)488更新で開始・完了の8.333 ms超過は0件です。処理量は同時に動く処理と実行環境によって変わります。

## 再現

Macの作業用コピーでNode.jsとヘッダー、Clang、Python、NumPy、manifold3dを使用します。v43・v45・v46・v48は検証専用の比較対象です。

```sh
set -e
sh build42.sh
python3 full.py
for i in 0 1 2 3; do node continuity49.cjs "$i" > "cont$i"; done
for a in base 0 45 90 135 160 165 180 225 270 315; do node sample49.cjs "$a"; done
python3 direct.py base 0 45 90 135 160 165 180 225 270 315
node around49.cjs
node compare.cjs ../koyomi-seven-motion-v48/runtime48.cjs > singles49.csv
node apex49.cjs ../koyomi-seven-motion-v43/runtime43.cjs ../koyomi-seven-motion-v48/runtime48.cjs > apex49.csv
node depth49.cjs ../koyomi-seven-motion-v43/runtime43.cjs ../koyomi-seven-motion-v48/runtime48.cjs > depth49.csv
node transitions49.cjs > transitions49.csv
node auditTransitions49.cjs ../koyomi-seven-motion-v43/runtime43.cjs ../koyomi-seven-motion-v45/runtime45.cjs ../koyomi-seven-motion-v48/runtime48.cjs ../koyomi-seven-motion-v46/baseline46.csv ../koyomi-seven-motion-v48/transitions48.csv > comparison49.csv
node endpoints49.cjs > endpoints49.csv
python3 cross49.py
python3 summarize49.py ../koyomi-seven-motion-v48/regression48.csv
python3 test49.py cadence 1 2 3 4 5 player
python3 summarize49.py timing
python3 balance49.py
```

© こまいろ日和／校内くらし試作部。独自の制作資料は権利を有する範囲で [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)。
