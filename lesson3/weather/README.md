## 実行方法

```bash
uv sync
uv run python src/main.py
```

## 構成

```
weather-app/
├── pyproject.toml
├── README.md
└── src/
    ├── main.py
    └── assets/          # weather.zip のSVGと天気コード.json
        ├── 100.svg
        ├── 101.svg
        └── 天気コード.json
```
