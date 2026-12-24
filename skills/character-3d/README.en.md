<!-- readme-header:start -->

<p align="center">
  <img src="./assets/readme/nyxie-logo.png" width="100" height="100" alt="character-3d">
</p>

<h1 align="center">character-3d</h1>

<p align="center">
  <strong>Give your AI assistant a character illustration and get a 3D model you can edit in Blender.</strong>
</p>

<p align="center">
  <a href="./README.md">中文</a> · <strong>English</strong> · <a href="./README.ja.md">日本語</a> | <a href="./SKILL.md">文档</a> | <a href="./CONTRIBUTING.md">贡献</a> | <a href="https://github.com/CheshireMew/character-3d/issues">反馈</a>
</p>

<p align="center">
  <a href="https://x.com/0xCheshire" title="X"><img src="https://img.shields.io/badge/X-%400xCheshire-000000?logo=x&amp;logoColor=white" alt="X：@0xCheshire"></a>
  <a href="https://t.me/CheshireBTC" title="Telegram"><img src="https://img.shields.io/badge/Telegram-CheshireBTC-26A5E4?logo=telegram&amp;logoColor=white" alt="Telegram：CheshireBTC"></a>
  <a href="https://blog.blacknico.com/" title="Blog"><img src="https://img.shields.io/badge/Blog-blog.blacknico.com-2E7D32?logo=rss&amp;logoColor=white" alt="博客：blog.blacknico.com"></a>
  <a href="https://blacknico.com/" title="Homepage"><img src="https://img.shields.io/badge/Home-blacknico.com-1F6FEB?logo=googlechrome&amp;logoColor=white" alt="个人主页：blacknico.com"></a>
</p>

<p align="center">
  <a href="https://github.com/CheshireMew/character-3d/stargazers"><img src="https://img.shields.io/github/stars/CheshireMew/character-3d?style=flat" alt="GitHub Stars"></a>
  <a href="https://github.com/CheshireMew/character-3d/forks"><img src="https://img.shields.io/github/forks/CheshireMew/character-3d?style=flat" alt="GitHub Forks"></a>
  <a href="https://github.com/CheshireMew/character-3d/blob/main/LICENSE"><img src="https://img.shields.io/github/license/CheshireMew/character-3d?style=flat" alt="Repository License"></a>
</p>

<!-- readme-header:end -->

## What can I do with it?

`character-3d` is a skill you install in your AI assistant. Send the assistant a drawing and describe the character you want to make. It runs Blender on your computer and shows you renders from different angles. You can ask for changes in the same chat or open the `.blend` file and keep working on it yourself.

| Your goal | What the assistant can do |
| --- | --- |
| Turn a drawing into a 3D character | Build from scratch or adapt your base mesh, model the outfit and accessories, set up materials and deliver the Blender project and scripts |
| Check the likeness | Overlay the drawing’s outline on a render from the same angle to pinpoint differences in shape, placement and proportion |
| Revise an existing model | Adjust the face, hair, outfit or colors, save a separate version and show both versions from the same angles |
| Animate the character | Adjust the rig, create blinks and speech shapes, and check for distortion and clipping during movement |
| Prepare a modeling guide | Turn artwork, turnaround sheets or video into an illustrated PDF with assembly notes and an index you can search by part or figure number |

### Example · Nyxie

<p align="center"><img src="./assets/readme/nyxie-art.png" width="30%" alt="Nyxie character artwork"><img src="./assets/readme/nyxie-front.png" width="23%" alt="Nyxie in Blender, front view"><img src="./assets/readme/nyxie-side.png" width="23%" alt="Side view"><img src="./assets/readme/nyxie-back.png" width="23%" alt="Back view"></p>

The original illustration is on the left. The front, side and back renders on the right come from the same Blender model.

[Download the Nyxie AI Modeling Guide](https://github.com/CheshireMew/character-3d/raw/refs/heads/main/examples/nyxie/nyxie-ai-modeling-guide.pdf) (PDF in Chinese, 79 pages, 23 MB)<br>
Repository path [`examples/nyxie/nyxie-ai-modeling-guide.pdf`](./examples/nyxie/nyxie-ai-modeling-guide.pdf)

## Getting started

Your AI assistant needs to support Agent Skills, read images, work with local files and run commands. Install Python 3 and Blender for modeling. For a guide alone, you can skip Blender and install the [PDF dependencies](references/tools.md).

### 1. Install the skill

With Node.js installed, run this command in a terminal and select your assistant.

```sh
npx skills add CheshireMew/character-3d
```

### 2. Ask in chat

**Create a model from artwork**

Attach your illustration. Include any side or back views so the assistant can see how the character looks from those angles.

> Use $character-3d to make a 3D character from this drawing. Start with the head and show me front and side views. Wait for my approval before building the full character. Send me the Blender project and renders when you're done.

**Revise an existing model**

Share the path to your `.blend` file and specify what to change and what to keep.

> Use $character-3d to revise this .blend file. Narrow the cheeks slightly and keep the chin and eyes as they are. Save a new version and show me a before-and-after comparison.

**Prepare a modeling guide**

> Use $character-3d to turn these references into a PDF modeling guide. Organize it by part, with proportions, materials and assembly notes. Flag any details the drawings leave unclear.

## Detailed guides

[Tool setup](references/tools.md) · [Base meshes and fitting](references/bases.md) · [Compare the model with the artwork](references/alignment.md) · [Modeling guides](references/model-guide.md) · [Expressions and animation](references/motion.md) · [Public tutorials](references/tutorials.md) (in Chinese)

## Star History

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/CheshireMew/character-3d/star-history/star-history-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="https://raw.githubusercontent.com/CheshireMew/character-3d/star-history/star-history.svg">
  <img alt="GitHub Star History for character-3d" src="https://raw.githubusercontent.com/CheshireMew/character-3d/star-history/star-history.svg">
</picture>

## License and assets

The skill, scripts and documentation are licensed under [MPL-2.0](LICENSE). Nyxie’s design, artwork, renders and sample guide are provided for demonstration and are excluded from that license. The repository does not include the character project, source meshes or textures. The [base mesh manifest](references/bases.json) lists sources and import settings. Check the terms for each third-party asset before use.
