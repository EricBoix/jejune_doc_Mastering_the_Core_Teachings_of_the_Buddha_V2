# jejune_doc_Mastering_the_Core_Teachings_of_the_Buddha_V2

<!-- omit from toc -->

## Table of contents<!-- omit from toc -->

- [jejune\_doc\_Mastering\_the\_Core\_Teachings\_of\_the\_Buddha\_V2](#jejune_doc_mastering_the_core_teachings_of_the_buddha_v2)
  - [The source](#the-source)
    - [Setting up jejune\_cli context](#setting-up-jejune_cli-context)

## The source

According to the [Integrated Daniel](https://www.integrateddaniel.info/book) the book

- was published in July 2018
- has a free version (thanks to [Aeon books](https://health.aeonbooks.co.uk//product/mastering-the-core-teachings-of-the-buddha/40590))
- that revised MCTB2 PDF version is [available online](https://www.integrateddaniel.info/s/MCTB2-Complete-PDF-Final-copy.pdf)

### Setting up jejune_cli context

Install and configure [`jejune_cli`](https://github.com/EricBoix/jejune_cli), then run `jejune doctor` to verify the configuration. This boils down to

```bash {"name":"jejune-cli-install","terminalRows":"20"}
cd `git rev-parse --show-toplevel`
uv tool install git+https://github.com/EricBoix/jejune_cli
jejune configuration init     
# Proceed with the configuration of the files located in .jejune/ sub-directory.
# CONVERT_DOC_DIR=. in the new repo's .jejune/env-config.

# Assert the configuration is sound with
jejune doctor
```
