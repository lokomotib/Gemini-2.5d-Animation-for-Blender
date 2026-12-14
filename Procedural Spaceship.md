## Skill: Procedural Spaceship Generator (Blender 5.2.3)

### Purpose
Synthesize complete, UV-free 3D sci-fi spacecraft, multi-stop procedural shaders, environmental weathering layers, and timeline animations inside **Blender 5.2.3** without external assets.

### Execution Command
Run Blender 5.2.3 in background mode invoking `scripts/spaceship_generator_5_2.py`:

```bash
blender --background --python scripts/spaceship_generator_5_2.py -- \
  --name "Hero_Ship" \
  --preset "Sleek Fighter" \
  --seed 42 \
  --location 0.0 0.0 0.0 \
  --anim "FLOAT" \
  --mat-anim "GLOW_PULSE" \
  --frames 120 \
  --json '{"wing_span": 9.5, "glow_color": [0.1, 0.85, 1.0, 1.0]}' \
  --save "/tmp/spaceship_scene.blend" \
  --render "/tmp/spaceship_shot.mp4"
```

### Supported CLI Arguments
- `--name`: Target mesh object name (supports multi-ship composition in one `.blend` file).
- `--preset`: One of `"Sleek Fighter"`, `"Heavy Cargo Hauler"`, `"Battle Cruiser"`, `"Stealth Interceptor"`, `"Retro Rocket"`, `"Alien Bio-Ship"`.
- `--seed`: Integer RNG seed for deterministic hull modulation and greeble placement.
- `--location X Y Z`: World-space coordinates for fleet placement.
- `--anim`: Object motion mode (`NONE`, `FLOAT`, `SPIN`, `PULSE`, `ORBIT`).
- `--mat-anim`: Shader animation mode (`NONE`, `FLOWING_TEXTURE`, `COLOR_CYCLE`, `GLOW_PULSE`).
- `--frames`: Timeline end frame (starts at frame `1`).
- `--json`: JSON dictionary overriding any of the 23 geometric or material parameters.
- `--save`: Output path for saving the generated `.blend` file.
- `--render`: Output path for rendering a still image (`.png`/`.jpg`) or H.264 `.mp4` animation via `BLENDER_EEVEE`.