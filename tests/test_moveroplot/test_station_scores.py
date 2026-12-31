"""Regression tests for station scores with missing observations."""

# Third-party
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

# First-party
from moveroplot import station_scores


def test_empty_station_scores_do_not_hide_other_models(tmp_path, capsys, monkeypatch):
    fig, axes = plt.subplots(1, 2, squeeze=False)
    monkeypatch.setattr(
        station_scores, "_initialize_plots", lambda *args, **kwargs: (fig, axes)
    )
    plotted = []
    monkeypatch.setattr(
        station_scores,
        "_add_datapoints",
        lambda **kwargs: plotted.append(kwargs["unit"]),
    )
    header = {
        "Parameter": ["DURSUN12"],
        "Start time": ["2017-01-01", "00:00"],
        "End time": ["2017-01-31", "00:00"],
    }
    models = {
        "missing": {
            "header": {**header, "Model version": ["missing"], "Unit": []},
            "df": pd.DataFrame({"station": {"ME": np.nan}}),
        },
        "valid": {
            "header": {**header, "Model version": ["valid"], "Unit": ["h"]},
            "df": pd.DataFrame({"station": {"ME": 0.0}}),
        },
    }

    station_scores._plot_and_save_scores(
        tmp_path, "DURSUN12", [["ME"]], "Test", {"19-24": models}, {}
    )

    assert plotted == ["h"]
    assert "No valid data" in capsys.readouterr().out
    assert "No valid data" in axes[0, 0].texts[0].get_text()
    assert (tmp_path / "station_scores_DURSUN12_19-24_ME.png").is_file()
    assert not plt.fignum_exists(fig.number)
