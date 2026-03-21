# data-pipeline-cli

[![CI](https://github.com/tsk-brc/data-pipeline-cli/actions/workflows/ci.yml/badge.svg)](https://github.com/tsk-brc/data-pipeline-cli/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

YAML 設定ファイルでデータ処理パイプラインを定義し、CLI から実行するツール。

## 概要

`dpipe` は、CSV / JSON / Excel の読み込み、フィルタ、集計、ソート、出力といったデータ処理を YAML で宣言的に定義し、コマンド一つで実行する CLI ツールです。

処理ステップはプラグイン形式で追加でき、`BaseStep` を継承するだけで自動的にパイプラインに組み込めます。

## 主な機能

- CSV / JSON / Excel の読み込み
- カラム選択、リネーム、型変換
- 条件フィルタ（pandas query 式）
- 列追加（pandas eval 式）
- null 行の除外
- ソート
- グループ集計（sum, mean, count 等）
- 統計サマリー出力
- CSV / JSON への書き出し
- YAML 設定ファイルによるパイプライン定義
- dry-run モード（実行せずに検証）
- 入力バリデーション（pydantic）

## ディレクトリ構成

```
data-pipeline-cli/
├── src/dpipe/
│   ├── cli.py              # Typer CLI (run / validate / init / version)
│   ├── pipeline.py         # パイプライン実行エンジン
│   ├── config.py           # YAML 設定の読み込み・バリデーション
│   ├── exceptions.py       # カスタム例外
│   └── steps/
│       ├── base.py         # BaseStep + ステップ自動登録
│       ├── readers.py      # ReadCsv, ReadJson, ReadExcel
│       ├── transforms.py   # SelectColumns, FilterRows, Sort, Rename, AddColumn, DropNulls, CastTypes
│       ├── aggregators.py  # GroupBy, Summary
│       └── writers.py      # WriteCsv, WriteJson
├── tests/                  # pytest テスト
├── sample/                 # サンプルデータ・設定
├── Makefile
├── pyproject.toml
└── .github/workflows/ci.yml
```

## セットアップ

```bash
git clone https://github.com/tsk-brc/data-pipeline-cli.git
cd data-pipeline-cli
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
```

## 使い方

### パイプラインを実行する

```bash
dpipe run sample/pipeline.yml
```

実行例:

```
Pipeline: sales-report
  売上データを加工して地域別サマリーを出力する

  [1/6] read_csv ... 15 rows loaded
  [2/6] add_column ... 15 rows
  [3/6] filter_rows ... 12 rows (dropped 3)
  [4/6] select_columns ... 12 rows
  [5/6] sort ... 12 rows
  [6/6] write_csv ... 12 rows

Done. 12 rows in final output.
```

### dry-run で検証する

```bash
dpipe run sample/pipeline.yml --dry-run
```

### 設定ファイルのバリデーション

```bash
dpipe validate sample/pipeline.yml
```

### サンプル設定を生成する

```bash
dpipe init my_pipeline.yml
```

## コマンド例

```bash
# サンプルパイプラインを実行
dpipe run sample/pipeline.yml

# dry-run（データを処理せず設定だけ検証）
dpipe run sample/pipeline.yml --dry-run

# 設定ファイルの文法チェック
dpipe validate sample/pipeline.yml

# テンプレート生成
dpipe init new_pipeline.yml

# バージョン確認
dpipe version
```

## 設定ファイル

YAML でパイプラインを定義します。

```yaml
name: sales-report
description: "売上データを加工して地域別サマリーを出力する"

steps:
  - type: read_csv
    params:
      path: sample/sales.csv

  - type: add_column
    params:
      name: revenue
      expression: "quantity * unit_price * (1 - discount)"

  - type: filter_rows
    params:
      condition: "revenue > 5000"

  - type: select_columns
    params:
      columns: [date, region, product, quantity, revenue]

  - type: sort
    params:
      by: revenue
      ascending: false

  - type: write_csv
    params:
      path: output/sales_report.csv
```

### 利用可能なステップ

| ステップ | 説明 | 必須パラメータ |
|---------|------|--------------|
| `read_csv` | CSV 読み込み | `path` |
| `read_json` | JSON 読み込み | `path` |
| `read_excel` | Excel 読み込み | `path` |
| `select_columns` | カラム選択 | `columns` (リスト) |
| `filter_rows` | 行フィルタ | `condition` (pandas query 式) |
| `sort` | ソート | `by`, `ascending` (省略可) |
| `rename_columns` | カラム名変更 | `mapping` (dict) |
| `add_column` | 列追加 | `name`, `expression` (pandas eval 式) |
| `drop_nulls` | null 行削除 | `subset` (省略可) |
| `cast_types` | 型変換 | `columns` (dict: カラム名→型) |
| `group_by` | グループ集計 | `by`, `agg` (dict: カラム名→集計関数) |
| `summary` | 統計サマリー | なし |
| `write_csv` | CSV 出力 | `path` |
| `write_json` | JSON 出力 | `path` |

### 独自ステップの追加

`BaseStep` を継承して `run()` を実装するだけで、自動的にレジストリに登録されます。

```python
from dpipe.steps.base import BaseStep
import pandas as pd

class MyCustomStep(BaseStep):
    def run(self, df: pd.DataFrame) -> pd.DataFrame:
        # 処理を書く
        return df
```

YAML では `my_custom_step` として利用できます（クラス名が自動で snake_case に変換されます）。

## 開発方法

```bash
# セットアップ
pip install -e ".[dev]"

# テスト
make test

# カバレッジ付きテスト
make test-cov

# リント
make lint

# フォーマット
make format

# リント + テスト
make check
```

## テスト

```bash
# 全テスト
pytest

# 特定ファイル
pytest tests/test_transforms.py

# 特定テスト
pytest -k test_filters_by_condition

# カバレッジ
pytest --cov=src/dpipe --cov-report=term-missing
```

テストは全て合成データを使用し、外部ネットワークや実ファイルへの依存がありません。

## 今後の改善案

- Parquet 出力対応
- パイプラインの並列実行
- ステップ間のデータ型チェック
- 実行ログの JSON 出力
- `dpipe list-steps` コマンド（利用可能なステップ一覧）
