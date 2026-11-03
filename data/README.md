# Data

Raw data is NOT committed. Download and place files as follows (details in DESIGN.md §5).

| Dataset | Use | Location |
|---|---|---|
| PlantVillage (tomato subset, 10 classes) | image model pre-training | `data/raw/plantvillage/` |
| PlantDoc | field-image test set (generalisation) | `data/raw/plantdoc/` |
| Self-collected greenhouse photos (Taichung, n≈300 target) | real-world test | `data/raw/field/` |
| IoT sensor logs (ESP32 node, 5-min) | environmental prior, risk models | InfluxDB, export `data/raw/sensor/*.csv` |
| CWA open weather data | outdoor weather context | API, cached to `data/raw/cwa/` |
| Knowledge base PDFs (植物保護手冊, extension fact sheets) | RAG | `data/kb/` |
