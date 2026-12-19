"""Tests for the command-line application."""

import pytest

from hydrocarbons_povray import main as app
from hydrocarbons_povray import povray


def test_main_writes_scene_without_rendering(tmp_path, monkeypatch):
    output = tmp_path / "ethane.pov"
    monkeypatch.setattr(
        app,
        "find_povray_executable",
        lambda _path: (_ for _ in ()).throw(AssertionError("unexpected render")),
    )

    app.main(["--molecule", "C2H6", "--output", str(output)])

    assert output.exists()
    assert "Carbon(" in output.read_text(encoding="utf-8")
    assert "Bond(" in output.read_text(encoding="utf-8")


def test_main_renders_to_png_with_matching_basename(tmp_path, monkeypatch):
    output = tmp_path / "ethane.pov"
    calls = {}
    monkeypatch.setattr(app, "find_povray_executable", lambda path: path or "pvengine")

    def record_render(executable, scene_path, image_path, dimensions):
        calls.update(
            executable=executable,
            scene_path=scene_path,
            image_path=image_path,
            dimensions=dimensions,
        )

    monkeypatch.setattr(app, "render_pov_file", record_render)

    app.main(
        [
            "--molecule",
            "C2H6",
            "--output",
            str(output),
            "--render",
            "--dimensions",
            "640x480",
            "--povray-path",
            "custom-povray",
        ]
    )

    assert calls == {
        "executable": "custom-povray",
        "scene_path": str(output),
        "image_path": str(output.with_suffix(".png")),
        "dimensions": "640x480",
    }


def test_povray_rejects_invalid_dimensions():
    for dimensions in ("800", "0x600", "widthxheight", "800x600x1"):
        with pytest.raises(ValueError):
            povray.render_pov_file("pvengine", "scene.pov", "scene.png", dimensions)


def test_find_povray_supports_unix_executable_name(monkeypatch):
    executable_names = []

    def find_executable(name):
        executable_names.append(name)
        return "povray" if name == "povray" else None

    monkeypatch.setattr(povray.shutil, "which", find_executable)

    assert povray.find_povray_executable() == "povray"
    assert executable_names == ["pvengine", "povray"]
