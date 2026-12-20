@echo off
setlocal
cd /d "%~dp0\.."
if exist .venv\Scripts\python.exe (
  .venv\Scripts\python.exe -m kashem.cli server --checkpoint artifacts\checkpoints\sft\latest.pt --tokenizer artifacts\tokenizer\kashem_bpe.json --device cpu
) else (
  python -m kashem.cli server --checkpoint artifacts\checkpoints\sft\latest.pt --tokenizer artifacts\tokenizer\kashem_bpe.json --device cpu
)
pause
