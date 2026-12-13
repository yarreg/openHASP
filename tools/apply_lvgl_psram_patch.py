Import("env")

import subprocess
from pathlib import Path

project_dir = Path(env["PROJECT_DIR"])
pioenv = env["PIOENV"]
lvgl_dir = project_dir / ".pio" / "libdeps" / pioenv / "lvgl"
lv_mem_c = lvgl_dir / "src" / "lv_misc" / "lv_mem.c"
patch_file = project_dir / "tools" / "lvgl-7.11.1-psram-pool.patch"

if lv_mem_c.is_file() and patch_file.is_file():
    text = lv_mem_c.read_text(encoding="utf-8", errors="replace")
    if "HASP_LV_MEM_PSRAM" not in text:
        print(f"[lvgl-psram-pool] Applying {patch_file.name} to {lvgl_dir}...")
        res = subprocess.run(
            ["git", "apply", "--whitespace=nowarn", str(patch_file)],
            cwd=str(lvgl_dir),
            capture_output=True,
            text=True,
        )
        if res.returncode != 0:
            res2 = subprocess.run(
                ["patch", "-p1", "-i", str(patch_file)],
                cwd=str(lvgl_dir),
                capture_output=True,
                text=True,
            )
            if res2.returncode != 0:
                raise RuntimeError(
                    f"Failed applying {patch_file}: git={res.stderr.strip()} patch={res2.stderr.strip()}"
                )
        updated = lv_mem_c.read_text(encoding="utf-8", errors="replace")
        if "HASP_LV_MEM_PSRAM" not in updated:
            raise RuntimeError("LVGL PSRAM pool patch applied but HASP_LV_MEM_PSRAM marker missing")
        print("[lvgl-psram-pool] Patch applied successfully.")
    else:
        print("[lvgl-psram-pool] Already applied.")
