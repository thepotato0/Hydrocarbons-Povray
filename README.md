# Hydrocarbons POV-Ray

Generate and render POV-Ray scenes for linear hydrocarbons.

![Rendered molecule of Hexane](/assets/Hexane.png "Hexane")
Rendered molecule of Hexane

## Requirements

- Python 3.12 or newer
- [uv](https://docs.astral.sh/uv/) for development and project commands
- [POV-Ray](https://www.povray.org/) installed and available on `PATH` when
  using the `--render` option

If POV-Ray is not on `PATH`, provide its executable path with `--povray-path`.

## Setup

```powershell
git clone https://github.com/thepotato0/Hydrocarbons-Povray.git
cd Hydrocarbons-Povray
uv sync --group dev
```

## Usage

Create a POV-Ray scene without requiring POV-Ray to be installed:

```powershell
uv run hydrocarbons-povray --molecule C2H6 --output ethane.pov
```

Create the scene and render a PNG:

```powershell
uv run hydrocarbons-povray --molecule C2H6 --output ethane.pov --render --dimensions 1200x900
```

When rendering, the PNG is written next to the scene using the same base name.
To select a non-default POV-Ray executable:

```powershell
uv run hydrocarbons-povray -m C2H2 -o ethyne.pov --render --povray-path "C:\Program Files\POV-Ray\v3.7\bin\pvengine.exe"
```

The accepted input is a formula containing carbon (`C`) and hydrogen (`H`),
such as `CH4`, `C2H6`, `C2H4`, or `C2H2`. Bond generation is restricted to a
valid **linear** carbon chain with carbon-carbon single, double, or triple
bonds; it does not infer branched structures, rings, stereochemistry, or
conformers.

## Development

Run the test suite and lint the package:

```powershell
uv run pytest
uv run pylint src/hydrocarbons_povray
```