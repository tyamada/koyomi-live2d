# 小坂こよみ VTube Studio用開発版 v2

[設定付きZIP](koyomi-vts-v2-short-blink.zip)を展開し、`koyomi-vts-v2-short-blink` フォルダーを VTube Studioの `Live2DModels` に入れて選びます。v1とは別のフォルダーで使ってください。[v1の導入案内](../vts-sdk50-v1/VTube-Studio.md)と同じ画面ボタンで操作できます。ZIPにはCubism SDK 5.0の実行データ、表情・モーションと設定を同梱しています。

## v3との動作比較

[眉と胴体の比較（無音・16秒）](../../docs/media/koyomi-v2-v3-brow-body-comparison.mp4)では、左がv2、右がv3です。左眉、右眉、胴体の左右、前後の順に4秒ずつ動かします。[v3の制作記録](../vts-sdk50-v3-tracking/README.md)から、採用音声I付きの自己紹介も確認できます。

## 展開前に設定付きZIPを照合する

ZIPだけを取得した場合は、保存先のフォルダーで次のコマンドを実行します（macOS）。ファイル名の後に `OK` と表示されれば、[固定版のZIP](https://github.com/tyamada/koyomi-live2d/blob/4ccb142e614e88d186bb8a478864b0af7d8d6ba8/development/vts-sdk50-v2-short-blink/koyomi-vts-v2-short-blink.zip) と一致します。

```sh
echo 'ffb68fffafb1ca50416dae231384ced8f1162096a294713f2b7da888940997a4  koyomi-vts-v2-short-blink.zip' | shasum -a 256 -c -
```

[現行版の照合表](../../SHA256SUMS) と固定版の照合表は、ほかのファイルの更新によって内容が異なります。旧公開元の手順と同じ条件で照合する場合は、[固定版の SHA256SUMS](https://raw.githubusercontent.com/tyamada/koyomi-live2d/4ccb142e614e88d186bb8a478864b0af7d8d6ba8/SHA256SUMS) を作業フォルダー直下に保存し、ZIPを `development/vts-sdk50-v2-short-blink/` に置きます。作業フォルダー直下で次を実行すると、照合表自体を確認してから対象のZIPだけを検査します。

```sh
python3 - <<'PY'
from hashlib import sha256
from pathlib import Path

checks = Path("SHA256SUMS").read_bytes()
if sha256(checks).hexdigest() != "35292c120fac5bd7266891617f1d9a06a22a69247025ec4aea5f9169b4211a7e":
    raise SystemExit("固定版の SHA256SUMS を使用してください")
path = Path("development/vts-sdk50-v2-short-blink/koyomi-vts-v2-short-blink.zip")
expected = {line[66:]: line[:64] for line in checks.decode().splitlines()}
if not path.is_file() or sha256(path.read_bytes()).hexdigest() != expected.get(str(path)):
    raise SystemExit(f"ZIPがないか、内容が一致しません　{path}")
print("OK", path)
PY
```

## v1からの変更点と確認結果

[v38](../../README.md)を基に書き出したVTube Studio向け[設定付き開発版v1](../vts-sdk50-v1/README.md)（モデル設定のコミット `4ee4b66`）を基準に、左右の開眼パラメータ `EyeOpenLeft → ParamEyeLOpen` と `EyeOpenRight → ParamEyeROpen` のVTube Studio側の平滑化を10から0にしました。入力と出力の範囲は各0〜1です。モデル、テクスチャ、6表情、物理設定、自己紹介の口パク曲線はv1と同一です。

Steam版VTube Studio 1.35.10で、同じ1470 × 922の画角で顔X 0°・−8°・+8°、両目・左目・右目に130 msと250 msの閉眼入力を送りました。130 msの9条件で、閉じる側の出力はv1の約0.065からv2の0.000になり、録画でも白目と虹彩の細い筋が消えました。片目閉じでは反対側の出力が1.000を保ちました。[API出力CSV](blink-api-comparison.csv)

採用音声Iの同条件での対照録画では、口が音声より後に動いた推定差は、冒頭・中盤・終盤の順にv1が36・32・32 ms、v2が36・32・28 msでした。両者の差は最大4 msで、録画1フレーム未満です。自己紹介の口パク曲線と音声ファイルを引き継ぎ、録画後の時間補正はしていません。[測定結果](verification.json)

VTube Studioでは実際のカメラ映像の代わりに公式APIから入力を送りました。カメラ入力を使ったときの開眼の揺れと、まばたきの見え方は未測定です。

[利用条件](LICENSE.md)。録画の音声は **VOICEVOX:春日部つむぎ（ノーマル／採用音声I）** で、CC BY 4.0の対象外です。[音声の利用条件](../../VOICE.md)
