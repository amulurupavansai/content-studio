# Sample Short: "The tallest building on Earth. Watch it disappear."

A 36-second 1080x1920 sample made only with free tools: Blender (3D), Kokoro (voice), Pillow and FFmpeg (motion, captions, sound). It is a trial, not a finished pipeline.

Needs Blender 5.3, FFmpeg, the Inter font, and `pip install kokoro-onnx soundfile numpy pillow`. Put `kokoro-v1.0.onnx` (saved as `kokoro.onnx`) and `voices-v1.0.bin` (saved as `voices.bin`) from the kokoro-onnx releases in a models folder.

Run from this folder:

    mkdir -p sprites
    python voice.py <models folder>                                   # voice.wav, timing.json
    blender -b --factory-startup --python sprites.py -- "$PWD" sprites  # about 3.5 min on 4 CPU cores
    python comp.py full                                               # tallest.mp4, about 45 s

Each object is rendered once in Blender with a fixed camera angle, and the zoom is done in 2D. Rendering every frame in Blender would take about an hour.
