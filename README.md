from pathlib import Path
from PIL import Image
import shutil, zipfile, os

# Source is the newly generated animated GIF (the file has a .png suffix but GIF content).
source = Path("/mnt/data/a_3x3_grid_nine_panels_image_a_sleek_high_deta.png")
assert source.exists(), "Generated animation source is missing."

base = Path("/mnt/data/NicolasButarbutar-GitHub-Profile")
assets = base / "assets"
assets.mkdir(parents=True, exist_ok=True)

gif_target = assets / "ikkoo-profile.gif"
shutil.copy2(source, gif_target)

# Verify the asset is genuinely animated and record its properties.
with Image.open(gif_target) as gif:
    assert gif.format == "GIF"
    frame_count = gif.n_frames
    dimensions = gif.size
    loop = gif.info.get("loop", None)
    duration = gif.info.get("duration", None)
    assert frame_count > 1, "The profile asset is not animated."

readme = r'''<p align="center">
  <img
    src="assets/ikkoo-profile.gif"
    alt="ikkoo — animated cyberpunk GitHub profile banner"
    width="100%"
  />
</p>

<p align="center">
  <strong>Backend / Systems Engineer</strong><br />
  Building useful things and sharing the work in public.
</p>

<p align="center">
  <a href="https://github.com/NicolasButarbutar">GitHub</a>
  &nbsp;·&nbsp;
  <a href="https://github.com/NicolasButarbutar?tab=repositories">Repositories</a>
</p>

---

## Identity, with signal

I'm **Nicolas J Grace Butarbutar**, also known as **ikkoo** — an Information Systems student at **Institut Teknologi Del**. I enjoy building web applications and learning how backend systems, data, and networks support useful products.

| Profile | Focus |
|---|---|
| Direction | Backend / Systems Engineering |
| Main focus | Blade · PHP · Python |
| Exploring | Java · SQL · Data Structures · Network Security |
| Approach | Learn by building, test carefully, and share useful work |

---

## What moves the work

<p align="center"><strong>Current focus · Ideas taking shape</strong></p>

<table>
  <tr>
    <td align="center" width="33%">
      <h2>01</h2>
      <strong>Blade</strong><br />
      <sub>Current focus</sub>
    </td>
    <td align="center" width="33%">
      <h2>02</h2>
      <strong>PHP</strong><br />
      <sub>Backend foundation</sub>
    </td>
    <td align="center" width="33%">
      <h2>03</h2>
      <strong>Python</strong><br />
      <sub>Problem-solving and automation</sub>
    </td>
  </tr>
</table>

<p align="center"><sub>Positioning is useful when the proof is close behind it.</sub></p>

---

## Built, shipped, shared

A selection of coursework and personal projects from my public repositories.

### Project constellation

```mermaid
flowchart TD
    I(("IKKOO"))
    A["UTS Practicum · PPW"]
    B["SIPUL-DEL · Laravel"]
    C["Portfolio · PPW Week 2"]
    D["Portfolio Repository"]

    I --- A
    I --- B
    I --- C
    I --- D

    classDef hub fill:#101827,stroke:#7C93D9,color:#E6EDF3,stroke-width:2px;
    classDef project fill:#171522,stroke:#E0645A,color:#E6EDF3,stroke-width:1px;
    class I hub;
    class A,B,C,D project;
```

<table>
  <tr>
    <td width="50%" valign="top">
      <strong><a href="https://github.com/NicolasButarbutar/UTS_PRAKTIKUM_PPW_12S24038_NICOLAS-J-GRACE-BUTARBUTAR">UTS_PRAKTIKUM_PPW</a></strong><br /><br />
      <sub>Web Programming and Testing practical project.</sub>
    </td>
    <td width="50%" valign="top">
      <strong><a href="https://github.com/NicolasButarbutar/ppw-2026-week5-12S24038">SIPUL-DEL · PPW Week 5</a></strong><br /><br />
      <sub>Library management web application built with Laravel, Blade, MVC, Eloquent ORM, and RESTful routing.</sub>
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <strong><a href="https://github.com/NicolasButarbutar/ppw-2026-week2-12S24038">Portfolio · PPW Week 2</a></strong><br /><br />
      <sub>Portfolio and web interface project using HTML and CSS.</sub>
    </td>
    <td width="50%" valign="top">
      <strong><a href="https://github.com/NicolasButarbutar/portofolio">portofolio</a></strong><br /><br />
      <sub>A dedicated repository for portfolio-related work.</sub>
    </td>
  </tr>
</table>

<p align="center"><sub>Four repositories · one continuous trail of learning, building, and improving.</sub></p>

---

## Momentum, made visible

<p align="center">
  <a href="https://github.com/NicolasButarbutar">
    <img src="https://img.shields.io/badge/GitHub-NicolasButarbutar-101827?style=for-the-badge&logo=github&logoColor=white" alt="GitHub profile" />
  </a>
  <a href="https://github.com/NicolasButarbutar?tab=repositories">
    <img src="https://img.shields.io/badge/Explore-Repositories-243B67?style=for-the-badge&logo=github&logoColor=white" alt="Explore repositories" />
  </a>
</p>

<p align="center">
  <sub>Every commit leaves a trace. Keep the signal moving.</sub>
</p>

---

## Make something worth noticing

<p align="center">
  I like working with people who care about craft, context,<br />
  and shipping the useful version.
</p>

<p align="center">
  <a href="https://github.com/NicolasButarbutar">
    <img src="https://github.com/NicolasButarbutar.png" width="104" alt="NicolasButarbutar GitHub avatar" />
  </a>
  <br />
  <strong>@NicolasButarbutar</strong>
  <br />
  <a href="https://github.com/NicolasButarbutar">Build the next chapter on GitHub.</a>
</p>

<p align="center"><sub>KEEP THE SIGNAL MOVING · IKKOO</sub></p>
'''

readme_path = base / "README.md"
readme_path.write_text(readme, encoding="utf-8")

# Also provide the README and GIF as standalone downloads.
standalone_readme = Path("/mnt/data/README.md")
standalone_readme.write_text(readme, encoding="utf-8")
standalone_gif = Path("/mnt/data/ikkoo-profile.gif")
shutil.copy2(gif_target, standalone_gif)

# Build a fresh ZIP containing the README and the referenced assets directory.
zip_path = Path("/mnt/data/NicolasButarbutar-GitHub-Profile.zip")
with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
    for file in base.rglob("*"):
        if file.is_file():
            zf.write(file, file.relative_to(base.parent))

# Confirm the archive contains both required files.
with zipfile.ZipFile(zip_path, "r") as zf:
    names = set(zf.namelist())
    assert "NicolasButarbutar-GitHub-Profile/README.md" in names
    assert "NicolasButarbutar-GitHub-Profile/assets/ikkoo-profile.gif" in names

print(f"Updated README: {standalone_readme.stat().st_size:,} bytes")
print(f"Animated GIF: {dimensions[0]}x{dimensions[1]}, {frame_count} frames, loop={loop}, frame duration={duration} ms, {standalone_gif.stat().st_size:,} bytes")
print(f"ZIP package: {zip_path.stat().st_size:,} bytes")
