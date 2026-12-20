# গবেষণার ভিত্তি ও রেফারেন্স

এই repository কোনো pretrained source model বা checkpoint পুনর্ব্যবহার করে না। তবু decoder-only Transformer-এর attention, feed-forward ও autoregressive next-token ধারণা প্রকাশিত গবেষণার ভিত্তিতে নেওয়া। এই codebase সেই ধারণাগুলোর নিজস্ব PyTorch implementation; এটি নতুন মৌলিক AI algorithm আবিষ্কারের দাবি করে না।

1. Vaswani et al. (2017), *Attention Is All You Need*: https://arxiv.org/abs/1706.03762 — Transformer architecture-এর মূল গবেষণা।
2. Hoffmann et al. (2022), *Training Compute-Optimal Large Language Models*: https://arxiv.org/abs/2203.15556 — compute budget অনুযায়ী model size এবং training token-এর অনুপাত নিয়ে empirical study।
3. PyTorch documentation, `scaled_dot_product_attention`: https://docs.pytorch.org/docs/stable/generated/torch.nn.functional.scaled_dot_product_attention.html — PyTorch tensor backend-এর attention kernel API; এটি pretrained model নয়।

এই রেফারেন্সগুলো architecture ও compute planning বোঝার জন্য, model weights বা training data হিসেবে অন্তর্ভুক্ত করা হয়নি।
