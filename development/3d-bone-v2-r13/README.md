# 小坂こよみ 3Dボーンv2 全パーツ再制作版 r13

Mac版VTube Studio 1.35.10で確認した開発版。おじぎの終盤に袖のしわが逆戻りする現象を修正した。

[VTube Studio用 改訂版ZIP](koyomi-bone-v2-rebuilt-r13-VTS-tail-migration-r1.zip) ／ [実行モデル](koyomi-bone-v2-rebuilt-r13/) ／ [実機確認記録](native-r13/README.md) ／ [測定データ](native-r13/native.json) ／ [Cubism Core検査](native-r13/core.csv)

ZIPを展開し、中の koyomi-bone-v2-rebuilt-r13 フォルダーをVTube StudioのLive2DModelsに配置する。既存のr13と同じモデルIDを使用するため、重複導入は避ける。元のr13を導入済みの場合はバックアップを取り、[おじぎのモーション](native-r13/gesture-thanks.motion3.json)だけを同名ファイルと入れ替えられる。このディレクトリのZIPと実行モデルはどちらも調整済み。

おじぎは冒頭0.4秒、動き2.1秒、末尾の待機0.5秒。末尾の待機により動きが終わってからフェードする。実機試験ではしわの番号が130まで進んで待機状態に復帰した。動作割り込み、実カメラ・マイク、高解像度配信は未検証。

[編集用CMO3（旧公開元）](https://github.com/tyamada/manga-prompt-kit/blob/3a568d0c6125bb6c2cb1d380d53bfb11c752becd/live2d/koyomi/development/3d-bone-v2-r13/koyomi-bone-v2-rebuilt-r13.cmo3) ／ [レイヤー原稿](koyomi-bone-v2-rebuilt-r13.psd) ／ [パーツ階層](tree.csv) ／ [改訂版のSHA-256](koyomi-bone-v2-rebuilt-r13-VTS-tail-migration-r1.zip.sha256)

© 2026 こまいろ日和／校内くらし試作部。独自素材の権利を有する範囲でCC BY 4.0。[出典・利用条件](koyomi-bone-v2-rebuilt-r13/LICENSE.md)。音声は含まない。

## 改訂版ZIPの照合

[旧配布版](https://github.com/tyamada/manga-prompt-kit/blob/3a568d0c6125bb6c2cb1d380d53bfb11c752becd/live2d/koyomi/development/3d-bone-v2-r13/koyomi-bone-v2-rebuilt-r13-VTS-tail.zip)のうち、同梱の `LICENSE.md` の参照先を更新しました。モデル・テクスチャ・モーションなど他のファイルは旧版と同一です。実機確認の記録は旧版のものです。

[照合ファイル](koyomi-bone-v2-rebuilt-r13-VTS-tail-migration-r1.zip.sha256) をZIPと同じ場所に保存し、展開前に `shasum -a 256 -c koyomi-bone-v2-rebuilt-r13-VTS-tail-migration-r1.zip.sha256` を実行してください。

- 改訂版のSHA-256　`bd079649711f13250ebe2b64be7a3ea54fd20866e1c691729d1677ce69838cd3`
- 旧版のSHA-256　`28014d098c7aedc9f34a5b25a3fe097c5fc2c2c2591f18b2e68f6ffe44dddd91`
