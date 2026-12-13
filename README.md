# POGC ROV SURVEY

A Kivy-based multi-pipeline ROV survey reporting application.

## Features
- Register multiple pipelines with their names and lengths.
- Pipeline-specific report archives, including view, edit, and delete.
- One survey-distance input per report. The entered distance is added to both the selected pipeline progress and the shared project progress (3066 km).
- Editing or deleting a report replays subsequent reports across all pipelines in chronological entry order.
- Ocean-inspired dark navy / teal interface with a generated ROV, subsea pipeline, and survey vessel hero image.
- Legacy `segment_hour` values remain supported when opening older saved reports; new reports store the same value under the legacy key for compatibility.

## Run
Install Kivy, then run:

```bash
pip install kivy
python main.py
```

Data is stored in `rov_reports.json` beside `main.py`.

## Note
The interface and Python syntax were validated in the build environment. A live GUI run requires Kivy and a graphical display, which were not available in the build environment.
