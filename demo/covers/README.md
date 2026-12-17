# Stable Diffusion cover generation

I generated these four covers on macOS in AUTOMATIC1111’s **txt2img** tab. I entered the prompts by hand and saved the original PNGs. The settings and seeds below come from those files.

| Setting | Value |
| --- | --- |
| Model | Stable Diffusion 1.5 |
| Checkpoint | `v1-5-pruned-emaonly.safetensors` |
| Model hash | `6ce0161689` |
| WebUI build | `v1.10.1-96-g1937682a` |
| Sampler | DPM++ 2M |
| Schedule | Karras |
| Sampling steps | 20 |
| CFG scale | 7 |
| Image size | 512 × 512 |

## Prompts and seeds

### Coast: From the Air

[coast-from-the-air.png](coast-from-the-air.png) · Seed `2350969586`

**Prompt**

> Watercolor book cover, aerial view of rugged British sea cliffs, teal waves curling into a small crescent bay, pale coastal mist, textured cold-pressed paper, simple vertical composition, open sky at the top for a title

**Negative prompt**

> text, letters, watermark, blurry, distorted hands, cluttered composition

### The Western Coast

[the-western-coast.png](the-western-coast.png) · Seed `3872298354`

**Prompt**

> Watercolor book cover of a lighthouse on a rocky coast, sweeping ocean, muted blues, soft morning light, blank space at the top for a title, no lettering

**Negative prompt**

Left blank.

### Coast: The Journey Continues

[coast-the-journey-continues.png](coast-the-journey-continues.png) · Seed `3390801161`

**Prompt**

> Watercolor book cover, winding footpath along grassy sea cliffs, small hiker in a red jacket walking toward a distant headland, golden evening light over a blue sea, textured cold-pressed paper, vertical composition, open space at the top for a title

**Negative prompt**

> text, letters, watermark, blurry, distorted hands, cluttered composition

### Retro Sci-Fi

[retro-sci-fi.png](retro-sci-fi.png) · Seed `3340510241`

**Prompt**

> Vintage science fiction book cover illustration, a lone astronaut standing in a greenhouse on Mars, lush ferns under a glass dome, red dust storm beyond the glass, warm amber lights, textured gouache, vertical composition, open space at the top for a title

**Negative prompt**

> text, letters, watermark, blurry, distorted hands, cluttered composition

## Generate covers from the catalog

The optional [Python cover script](../../SourceCode/BookCover.py) builds prompts from book titles and uses keywords or descriptions when available. It calls the local WebUI’s `/sdapi/v1/txt2img` endpoint and writes PNGs for the gallery. Its defaults are 768 × 1152, 30 steps, and CFG 8. It uses the checkpoint selected in the WebUI.

[Run the cover script and rebuild the gallery](../../SourceCode/README.md#optional-covers).
