# ডেটা গভর্ন্যান্স ন্যূনতম নীতি

1. প্রতিটি source-এর নাম, URL/উৎপত্তি, collection date, license/terms, permitted purpose, locale/language এবং responsible owner লিখুন।
2. public website মানেই training permission নয়। copyrighted content ব্যবহারের আগে license, permission ও প্রযোজ্য আইন যাচাই করুন।
3. ব্যক্তিগত তথ্য, account credentials, private conversation, children data, health/financial details—explicit legal basis and consent ছাড়া corpus-এ নেবেন না।
4. normalize, exact+near deduplicate, boilerplate removal, spam filtering, language identification এবং quality sampling করুন।
5. validation/test set training data থেকে আলাদা রাখুন; benchmark questions training corpus-এ ঢুকেছে কি না পরীক্ষা করুন।
6. poisoned data, prompt injection, malicious instructions এবং unsafe procedural content-এর জন্য review/filtering রাখুন।
7. source-level removal request এলে কোন shard/checkpoint প্রভাবিত তা trace করার data lineage রাখুন।
8. training run-এর সাথে corpus manifest, tokenizer hash, config, code revision, random seed, hardware profile ও evaluation report সংরক্ষণ করুন।
