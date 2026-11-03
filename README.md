# 🌱 AI Plant Doctor

**A Domain AI Agent that diagnoses plant problems the way a plant doctor does.** It combines a leaf photo, IoT environmental sensors (temperature, humidity, soil moisture, light, leaf wetness) and plant-pathology knowledge (disease triangle, TOMCAST risk model, IPM), and it asks follow-up questions when it is not sure.

> AIoT Final Project. Current stage: **Proposal** (2026-11-03)

## Why

- Image-only AI drops from 99% accuracy on lab images to 31–68% on field images.
- LLM chatbots do not read the environment and can give unsupported advice.

AI Plant Doctor fuses three kinds of evidence:
- image evidence;
- sensor evidence;
- knowledge evidence.

It then gives a ranked differential diagnosis with a confidence score and IPM recommendations backed by citations. See [docs/Proposal.md](docs/Proposal.md).

## Proposal Deliverables

| Item | File |
|---|---|
| Proposal document | [docs/Proposal.docx](docs/Proposal.docx) (source: [docs/Proposal.md](docs/Proposal.md)) |
| Proposal slides | [docs/Proposal.pptx](docs/Proposal.pptx) |
| System design | [DESIGN.md](DESIGN.md) |
| Architecture / Flowchart | [docs/figures/](docs/figures/) |

## Installation

```bash
git clone https://github.com/<your-account>/ai-plant-doctor.git
cd ai-plant-doctor
python -m pip install -r requirements.txt
```

## How to Run

```bash
python -m pytest                       # run the prototype tests (risk models, fusion, agent loop)
python docs/figures/make_figures.py    # regenerate architecture/flowchart figures
```

Quick try of the domain risk models:

```python
import sys; sys.path.insert(0, "src")
from plant_doctor.domain.risk_models import environmental_prior
print(environmental_prior([22]*24, [95]*14 + [70]*10))
# {'early_blight': 0.75, 'septoria_leaf_spot': 0.75, 'gray_mold': 0.58, ...}
```

## Demo

To be added in the implementation stage: a LINE Bot demo video and screenshots.

## Repository Layout

See [DESIGN.md §8](DESIGN.md#8-implementation).

## Team

| Name | Student ID | Role |
|---|---|---|
| ____ | ____ | IoT / data pipeline |
| ____ | ____ | AI model / agent |
