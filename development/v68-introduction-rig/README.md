# 小坂こよみ v68 表情と体の傾き

[v67](../v67-breathing/README.md)（旧公開元のコミット `fc06d69`）を基に、右の笑い目を個別に操作できるようにし、浅い笑顔で開口を少し狭めました。体の傾きは肩と胸元を中心に反映し、頭と首の上端は固定します。

## 紹介ショートでの操作目安

| パラメータ | 既定値 | 使い方 |
| --- | ---: | --- |
| `ParamEyeRSmile` | 0 | 右の笑い目は0〜1。軽い笑顔では0.25〜0.65を目安にします。 |
| `ParamEyeLSmile` | 0 | 左の笑い目は0〜1。笑って目を閉じるときは開閉と組み合わせます。 |
| `ParamBodyAngleZ` | 0 | 体の傾きは−2.5〜+2.5を目安にします。モデルの範囲は−5〜+5です。 |
| `ParamBreath` | 0 | 0〜1で呼吸を表現します。v67から引き継いだ周期は4秒です。 |

## 再生と比較

[実行用フォルダー](runtime/)の全6件を、テクスチャのサブフォルダーも含めて同じ構成で取得します。Cubism Viewerで [`runtime/koyomi-v68.model3.json`](runtime/koyomi-v68.model3.json) を開きます。`Breathing` を再生すると呼吸を確認できます。呼吸と表示設定はv69、テクスチャはv66、物理設定はv40の同一データをv68のファイル名で収録しました。編集用CMO3と単体音声は含みません。

[12秒の比較動画](preview/koyomi-v67-v68-comparison.mp4)では左がv67、右がv68です。同じ音声から同時刻の開口値を求めています。[正面と左右の斜め](preview/combination-check.jpg)・[右45度から80度](preview/profile-check.jpg)も比較できます。

[制作時の検証記録](verification.json)ではCubism Coreで正面・左右8度・右45度・中間・右80度の向きに、体の傾き、目の開閉、視線、発話口、髪揺れ、呼吸を組み合わせて360通りを確認しました。体を傾けたときの頭部の頂点移動は0ピクセルで、まばたきに伴う虹彩の幅・高さの差は原画座標で0.001ピクセル未満でした。閉眼直前に左目の線が重なる場合があります。[v69](../v69-smile-blink/README.md)で表示時間を短縮しました。

**復元後の再生確認**　実行用の6件を復元し、Cubism Viewer 5.3.05で `Breathing` を再生して呼吸の動きを確認しました。

**未検証の範囲**　配信アプリでの再生、体の傾き（`ParamBodyAngleZ`）が推奨範囲の−2.5〜+2.5を外れる組み合わせ、大きく横を向いたときに横向き専用の目に右の笑い目を重ねる操作は未検証です。

独自部分には権利を保有する範囲で[CC BY 4.0](../../LICENSE.md)を適用します。**VOICEVOX:春日部つむぎ**（ノーマル）の合成音声はCC BY 4.0の対象外です。[音声の出典と利用条件](../../VOICE.md)

## 固定版から実行用の6件を復元する

[固定版 `4ccb142`](https://github.com/tyamada/koyomi-live2d/tree/4ccb142e614e88d186bb8a478864b0af7d8d6ba8) を含むGitリポジトリのルートで、GitとPython 3を使って実行します。作業中のブランチやファイルは変更しません。先に固定版の照合表と実行用6件を検証し、新しいフォルダーに復元します。出力先 `$HOME/koyomi-v68-restored` が既にある場合は、未使用のパスに変更してください。

```bash
python3 - . "$HOME/koyomi-v68-restored" <<'PY'
from pathlib import Path
import hashlib, subprocess, sys

repo, dest = map(Path, sys.argv[1:])
revision = "4ccb142e614e88d186bb8a478864b0af7d8d6ba8"
prefix = "development/v68-introduction-rig/runtime/"
data = {}
checks = subprocess.check_output(["git", "-C", repo, "show", revision + ":SHA256SUMS"])
if hashlib.sha256(checks).hexdigest() != "35292c120fac5bd7266891617f1d9a06a22a69247025ec4aea5f9169b4211a7e":
    raise SystemExit("固定版の照合表が一致しません")
for line in checks.decode("utf-8").splitlines():
    digest, path = line.split("  ", 1)
    if not path.startswith(prefix):
        continue
    name = path[len(prefix):]
    if Path(name).is_absolute() or ".." in Path(name).parts:
        raise SystemExit("不正な出力先")
    content = subprocess.check_output(["git", "-C", repo, "show", revision + ":" + path])
    if hashlib.sha256(content).hexdigest() != digest:
        raise SystemExit(f"照合不一致 {name}")
    data[name] = content

if len(data) != 6:
    raise SystemExit("実行用ファイルの不足")
dest.mkdir(parents=True, exist_ok=False)
for name, content in data.items():
    file = dest / name
    file.parent.mkdir(parents=True, exist_ok=True)
    file.write_bytes(content)
    if file.read_bytes() != content:
        raise SystemExit(f"書き込み不一致 {name}")
print(dest / "koyomi-v68.model3.json")
PY
```

成功するとモデル設定ファイルのパスが表示されます。Cubism Viewerでそのファイルを開き、`Breathing` を再生してください。途中でエラーが出た場合は出力を使わず、固定版の取得状況と出力先を確認してください。

## 固定版の実行用ファイルと比較資料を照合する

実行用6件、比較動画1件、確認画像2件、測定結果1件の計10件を照合します。[固定版 `4ccb142`](https://github.com/tyamada/koyomi-live2d/tree/4ccb142e614e88d186bb8a478864b0af7d8d6ba8) を展開し、ルートで次のコマンドを実行してください。Python 3が必要です。

個別に取得する場合は、作業フォルダー直下に[固定版の SHA256SUMS](https://raw.githubusercontent.com/tyamada/koyomi-live2d/4ccb142e614e88d186bb8a478864b0af7d8d6ba8/SHA256SUMS) を保存し、対象ファイルを `development/v68-introduction-rig/` 以下に元の階層のまま置きます。この場合は作業フォルダー直下で実行します。現行版の照合表とは内容が異なります。

```sh
python3 - <<'PY'
from hashlib import sha256
from pathlib import Path

checks = Path("SHA256SUMS").read_bytes()
if sha256(checks).hexdigest() != "35292c120fac5bd7266891617f1d9a06a22a69247025ec4aea5f9169b4211a7e":
    raise SystemExit("固定版の SHA256SUMS を使用してください")
prefix = "development/v68-introduction-rig/"
targets = {}
for line in checks.decode("utf-8").splitlines():
    digest, name = line.split("  ", 1)
    if name.startswith(prefix) and name != prefix + "README.md":
        targets[name] = digest
if len(targets) != 10:
    raise SystemExit("照合対象が10件そろっていません")
for name, digest in targets.items():
    path = Path(name)
    if not path.is_file() or sha256(path.read_bytes()).hexdigest() != digest:
        raise SystemExit(f"ファイルがないか、内容が一致しません　{name}")
    print("OK", name)
PY
```

最初に照合表自体を検証します。続いて各ファイルに `OK` が表示され、合計10件になれば一致です。
