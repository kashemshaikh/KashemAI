# গবেষণা রোডম্যাপ ও Compute পরিকল্পনা

## Phase 0 — Reproducible software (এখন)

লক্ষ্য: build/test, tokenizer round-trip, forward/backward, checkpoint save/load, tiny CPU training, local chat runtime। বড় training নয়। exit criteria: সব unit test পাস, checkpoint পুনরায় load, fixed seed-এ reproducible loss trend।

## Phase 1 — Bengali data foundation

কাজ: বাংলা সাহিত্য/শিক্ষা/বিজ্ঞান/সংবাদ/সরকারি নথি/প্রযুক্তি/কথোপকথনের অনুমতিপ্রাপ্ত corpus; dialect coverage; Unicode normalization; quality ranking; exact+near dedup; PII and harmful-content review; source/license manifest; train/validation/test split।

Exit criteria: documented data rights, dedup report, language/domain balance, held-out data leakage check, human quality audit।

## Phase 2 — Small baseline models

প্রথমে 10M–100M parameter range-এ controlled experiments করুন; model size বাড়ানোর আগে tokens/sec, validation loss, memory use, energy and checkpoint recovery মাপুন। CPU দিয়ে code correctness ও tiny experiments; GPU pilot দিয়ে throughput study।

## Phase 3 — Compute pilot

একটি ছোট accelerator cluster-এ benchmark করুন। GPU/accelerator count নির্ধারণ করবেন measured throughput ও target token budget থেকে—শুধু marketing FLOPS থেকে নয়। Measure: sustained tokens/sec, utilization, interconnect bandwidth, storage read throughput, failure rate, checkpoint time, cooling/power consumption, total cost per training token।

## Phase 4 — Scaled pretraining

Distributed training, optimizer sharding, mixed precision, sequence packing, activation checkpointing, reliable data streaming এবং multi-node checkpoint recovery implement করুন। 1B-class model-এ যাওয়ার আগে 100M-class run-এ loss curve এবং benchmark scaling যাচাই করুন।

## Phase 5 — Assistant alignment

Large supervised conversation dataset; assistant-only SFT; tool-use examples; preference ranking; red-team; safety policy; refusal calibration; hallucination evaluation; privacy and memorization tests। Human review ছাড়া automatic score যথেষ্ট নয়।

## Phase 6 — Production service

API না ব্যবহার করেও নিজের private inference server, auth, role-based access, rate limits, encryption, logs with PII minimization, backup/restore, model registry, rollback, disaster recovery ও security review তৈরি করা যায়।

## CPU-only বাস্তবতা

CPU-only development বাধ্যতামূলক হলে CPU seed config-এ থাকুন। শত-কোটি/বিলিয়ন parameter pretraining CPU-only-তে দীর্ঘকালীন, উচ্চ বিদ্যুৎ ও hardware bottleneck তৈরি করে। আপনার পরিকল্পিত বড় budget ভবিষ্যতে accelerator infrastructure অনুমোদন করতে পারে, কিন্তু প্রথমে pilot ও independent cost model আবশ্যক।

## Budget governance (১০,০০০ কোটি টাকা স্কেলের পরিকল্পনার আগে)

বড় capital commitment-এর আগে আলাদা workstream ও milestone-gated tranche রাখুন: (1) data rights and curation, (2) research/engineering team, (3) compute and networking, (4) power/cooling/site, (5) storage/backup/security, (6) safety/evaluation, (7) inference and maintenance। প্রত্যেক tranche-এর deliverable, measurable acceptance test, total cost of ownership, utilization target ও stop/go gate লিখিত করুন। এই repository কোনো procurement specification নয়।
