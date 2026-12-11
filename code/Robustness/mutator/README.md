Prototype pollution folder from Secbench.js has been provided that has been adapted to work in Deno as well.

Initially navigate to prototype-pollution_FULL and install necessary node modules using `npm install`

Then run the mutator using:

```
python 1_mutator.py <folder-name>
```

After that, use `2_coderunner.py` to run generated code
Finally, results can be analyzed using `3_result_counter.py`
