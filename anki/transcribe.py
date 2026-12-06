# /// script
# requires-python = ">=3.11"
# dependencies = ["faster-whisper", "nvidia-cublas-cu12", "nvidia-cudnn-cu12"]
# ///
"""Transcribe lectures for anki/transcripciones. Run: uv run anki/transcribe.py OUTDIR FILE..."""
import sys, os, glob, site, subprocess
import numpy as np
from pathlib import Path
if "NVIDIA_WHEELS" not in os.environ:  # cuBLAS/cuDNN from the nvidia-* wheels; the loader reads the path only at startup
    libs = [l for d in site.getsitepackages() for l in glob.glob(f"{d}/nvidia/*/lib")]
    os.environ["LD_LIBRARY_PATH"] = ":".join(libs + [os.environ.get("LD_LIBRARY_PATH", "")])
    os.environ["NVIDIA_WHEELS"] = "1"
    os.execv(sys.executable, [sys.executable, *sys.argv])
from faster_whisper import WhisperModel, BatchedInferencePipeline

out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)
model = WhisperModel("large-v3", device="cuda", compute_type="float16")
pipe = BatchedInferencePipeline(model)
PROMPT = "Clase de Sistemas Operativos II: semáforos, exclusión mutua, interbloqueo, monitores, paso de mensajes, algoritmo del banquero, entrada/salida, disco, RAID, sistema de ficheros, inodos."
for f in sys.argv[2:]:
    dst = out / (Path(f).stem + ".txt")
    if dst.exists():
        continue
    pcm = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", f, "-f", "s16le", "-ac", "1", "-ar", "16000", "-"],
                         check=True, capture_output=True).stdout  # PyAV's decoder breaks across versions
    audio = np.frombuffer(pcm, np.int16).astype(np.float32) / 32768
    segs, _ = pipe.transcribe(audio, language="es", batch_size=4, initial_prompt=PROMPT, vad_filter=True)
    pages, cur = [[]], 0
    for s in segs:
        while int(s.start // 60) > cur:
            pages.append([]); cur += 1
        pages[-1].append(f"[{int(s.start//60):02}:{int(s.start%60):02}] {s.text.strip()}")
    dst.with_suffix(".tmp").write_text("\n\f".join("\n".join(p) for p in pages) + "\n\f")
    dst.with_suffix(".tmp").rename(dst)
    print("done", dst, flush=True)
