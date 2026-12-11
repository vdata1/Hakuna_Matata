This is the windows and Deno compatible version of Secbench.js used in this paper

1. Firstly need to install packages by traversing each folder and using command `npm install`
2. For redos/ deno needs .cjs extension for utils.js file and bun needs .mjs extension
   Need to run these separately
3. For path-traversal/ need to manually create a sample flag.html final in root so that path-traversal can access it
4. To run test cases, use `code_runner.py` and specify folder names within `TOP_DIRS`
5. To run path-traversal test cases, need to use `code_runner_path_traversal.py`
6. To count and verify vulnerable and non-vulnerable cases, use counter.py
