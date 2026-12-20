# বাস্তবায়নের সীমানা ও নিরাপত্তা

1. এই release-এ model brain Genesis 0.1-এর random-init KashemLM। নতুন capability services model-কে trained reasoning ক্ষমতা দেয় না।
2. AgentTeam কেবল deterministic orchestration; handler-এ local model call যুক্ত না করলে agents বুদ্ধিমান হবে না।
3. Planning baseline template; model-generated plan যাচাই ও approval ছাড়া execute করা যাবে না।
4. Search query DuckDuckGo-তে যায়; private prompt, memory, document বা full chat পাঠানো হয় না। Search result untrusted এবং prompt injection থাকতে পারে।
5. Memory SQLite database plain local file; production-এর আগে OS access control, encryption at rest, authentication, retention/export/delete policy যোগ করতে হবে।
6. Safety redaction heuristic; পূর্ণ DLP বা security filter নয়।
7. CodingLab Python AST parse করে; code execution করে না। ভবিষ্যৎ execution হলে network-disabled, non-root, resource-limited disposable sandbox লাগবে।
8. PDF parsing ঐচ্ছিক pypdf dependency; OCR/scanned PDF support নেই।
9. Evaluation heuristic ও perplexity; factual correctness বা reasoning ability মাপে না।
10. Distributed GPU training, vision, speech, video এবং production-grade agent autonomy এই release-এর scope-এ নেই।
