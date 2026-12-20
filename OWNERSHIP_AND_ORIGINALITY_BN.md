# Source ও model independence

এই নতুন repository আগের KashemAI ZIP-এর source structure পুনঃব্যবহার করে না। এখানে থাকা Python source, tests, configs ও docs এই Genesis scaffold-এর জন্য নতুনভাবে লেখা হয়েছে। আগের Qwen3 integration, external model downloader এবং third-party checkpoint ব্যবহার করা হয়নি।

প্রকল্পের owner নিজের data দিয়ে tokenizer train, model weights train, checkpoint version এবং code modify করতে পারবেন। তবে এই delivery কোনো আইনগত assignment বা trademark registration নয়; বাণিজ্যিক ব্যবহারের আগে project owner-এর legal review করা উচিত।

PyTorch একটি third-party numerical-computing dependency; এটি pretrained AI model নয়। এর license ও dependency notices আলাদা করে সংরক্ষণ করতে হবে। Transformer family-এর মৌলিক ধারণা প্রকাশিত গবেষণা থেকে এসেছে; source implementation এবং KashemAI-এর learned weights এই project run-এ তৈরি হবে।
