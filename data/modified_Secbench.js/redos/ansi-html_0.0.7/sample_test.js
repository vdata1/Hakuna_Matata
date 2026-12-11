// convert this to JS and run 

const ansiHtml = require("ansi-html");
const { performance } = require("node:perf_hooks");

for (let n = 10; n <= 30; n++) {
    const input = "\x1B[0m\x1B[" + "0".repeat(n);

    const start = performance.now();
    ansiHtml(input);
    const end = performance.now();

    console.log(n, end - start);
}