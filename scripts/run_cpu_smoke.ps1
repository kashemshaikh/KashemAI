$ErrorActionPreference = "Stop"
$Py = if (Test-Path .\.venv\Scripts\python.exe) { ".\.venv\Scripts\python.exe" } else { "python" }
New-Item -ItemType Directory -Force datasets\processed, artifacts\tokenizer, artifacts\checkpoints | Out-Null
& $Py -m kashem.cli prepare datasets\raw\sample_corpus.txt --output datasets\processed\train.txt
& $Py -m kashem.cli tokenizer --input datasets\processed\train.txt --output artifacts\tokenizer\kashem_bpe.json --vocab-size 512 --max-train-bytes 100000
& $Py -m kashem.cli pretrain --input datasets\processed\train.txt --tokenizer artifacts\tokenizer\kashem_bpe.json --config configs\cpu_seed.json --steps 10 --batch-size 2 --device cpu
& $Py -m kashem.cli sft --input datasets\raw\sample_instruction.jsonl --tokenizer artifacts\tokenizer\kashem_bpe.json --checkpoint artifacts\checkpoints\pretrain\latest.pt --output artifacts\checkpoints\sft --steps 10 --batch-size 2 --device cpu
Write-Host "CPU smoke run completed. This tiny run is not a capable assistant yet." -ForegroundColor Green
