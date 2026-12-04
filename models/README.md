# Model weights

The project uses the following publicly available SmolLM2-Instruct GGUF files from Hugging Face. Download on the head node to the shared `~/campusgpt/models` directory. The weights are not included in Git.

| Repository (bartowski) | Remote filename | Local filename |
|---|---|---|
| SmolLM2-135M-Instruct-GGUF | SmolLM2-135M-Instruct-Q4_K_M.gguf | smollm2-135m-q4.gguf |
| SmolLM2-135M-Instruct-GGUF | SmolLM2-135M-Instruct-Q8_0.gguf | smollm2-135m-q8.gguf |
| SmolLM2-360M-Instruct-GGUF | SmolLM2-360M-Instruct-Q4_K_M.gguf | smollm2-360m-q4.gguf |

```bash
cd ~/campusgpt/models
for row in '135M Q4_K_M 135m-q4' '135M Q8_0 135m-q8' '360M Q4_K_M 360m-q4'; do
  read -r size quant localname <<< "$row"
  curl -fL --retry 3 "https://huggingface.co/bartowski/SmolLM2-${size}-Instruct-GGUF/resolve/main/SmolLM2-${size}-Instruct-${quant}.gguf" -o "smollm2-${localname}.gguf"
done
sha256sum -c SHA256SUMS
```

Checksums below are the team's recorded files, not guarantees that upstream `main` is unchanged. If a checksum differs, investigate before benchmarking. Respect upstream model and software licenses.
