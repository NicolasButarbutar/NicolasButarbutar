from pathlib import Path
from PIL import Image
import shutil
import zipfile

base = Path("/mnt/data/NicolasButarbutar-GitHub-Profile")
assets = base / "assets"
assets.mkdir(parents=True, exist_ok=True)

source_gif = Path("/mnt/data/ghostwriter_images/generated/a_single_image_a_2_row_3_column_grid_of_six_fra_1.gif")
target_gif = assets / "ikkoo-profile.gif"
shutil.copy2(source_gif, target_gif)

readme = r'''<p align="center">
  <img src="assets/ikkoo-profile.gif" alt="ikkoo — animated futuristic GitHub profile banner" width="100%" />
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

I'm **Nicolas J Grace Butarbutar**, also known as **ikkoo**. I'm an Information Systems student at **Institut Teknologi Del**, interested in building web applications and understanding how backend systems support useful products.

| Profile | Focus |
|---|---|
| Role | Backend / Systems Engineering |
| Main stack | Blade · PHP · Python |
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
      <sub>Building the backend foundation</sub>
    </td>
    <td align="center" width="33%">
      <h2>03</h2>
      <strong>Python</strong><br />
      <sub>Expanding problem-solving skills</sub>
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

<p align="center">
  <sub>Four repositories · one continuous trail of learning, building, and improving.</sub>
</p>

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

My GitHub profile contains the live contribution graph, repository activity, and the latest public work.

<p align="center"><sub>Every commit leaves a trace. Keep the signal moving.</sub></p>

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

# Save the README both in the package and at the convenient root download path.
(base / "README.md").write_text(readme, encoding="utf-8")
root_readme = Path("/mnt/data/README.md")
root_readme.write_text(readme, encoding="utf-8")

# Also make the GIF available as a separate file.
separate_gif = Path("/mnt/data/ikkoo-profile.gif")
shutil.copy2(target_gif, separate_gif)

# Package the README and its required relative asset together.
zip_path = Path("/mnt/data/NicolasButarbutar-GitHub-Profile.zip")
with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
    for file in base.rglob("*"):
        if file.is_file():
            zf.write(file, file.relative_to(base.parent))

# Verify the GIF is animated and all required files exist.
gif_check = Image.open(target_gif)
print("README:", root_readme.exists(), f"({root_readme.stat().st_size:,} bytes)")
print("GIF:", target_gif.exists(), gif_check.format, gif_check.size, "frames:", gif_check.n_frames)
print("ZIP:", zip_path.exists(), f"({zip_path.stat().st_size:,} bytes)")
