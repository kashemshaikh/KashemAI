# KashemAI এক-কমান্ড সেটআপ

## Windows PowerShell — GitHub থেকে সরাসরি download ও install

PowerShell-এ নিচের এক লাইন চালান (এই লাইনটি GitHub-এর বর্তমান default branch নিজে খুঁজে নিয়ে `setup/setup.ps1` চালায়):

```powershell
$repo = Invoke-RestMethod 'https://api.github.com/repos/kashemshaikh/KashemAI' -Headers @{ 'User-Agent' = 'KashemAI-Setup' }; $url = "https://raw.githubusercontent.com/kashemshaikh/KashemAI/$($repo.default_branch)/setup/setup.ps1"; Invoke-Expression (Invoke-RestMethod -Uri $url -Headers @{ 'User-Agent' = 'KashemAI-Setup' })
```

ডিফল্ট installation directory: `$HOME\KashemAI`। অন্য directory চাইলে `KASHEMAI_HOME` environment variable সেট করুন:

```powershell
$env:KASHEMAI_HOME = 'D:\AI\KashemAI'
```

তারপর উপরের এক-লাইন command চালান। Python 3.10+ লাগবে; Python 3.11/3.12 সুপারিশ করা হয়।

## Linux / macOS

```bash
git clone https://github.com/kashemshaikh/KashemAI.git
cd KashemAI
bash setup/setup.sh
```

## কী ইনস্টল হয়

- প্রকল্পের virtual environment (`.venv`)
- `pyproject.toml`-এ ঘোষিত PyTorch dependency
- KashemAI editable package
- PDF/document extra (`pypdf`)
- development/test extra (`pytest`)
- Python compile, package import এবং automated test checks

## কী ইনস্টল/তৈরি হয় না

- কোনো Qwen/অন্যান্য pretrained model বা hosted AI API নয়
- নিজস্ব training data নয়
- বড় training run বা trained checkpoint নয়
- Cloudflare Tunnel/DNS configuration নয়

প্রথমে নিজের অনুমতিপ্রাপ্ত বাংলা corpus প্রস্তুত করে tokenizer → pretraining → SFT চালাতে হবে। `kashem-server` চালাতে tokenizer এবং SFT checkpoint দুটিই দরকার। Cloudflare-এর জন্য `setup/CLOUDFLARE_BN.md` দেখুন।
