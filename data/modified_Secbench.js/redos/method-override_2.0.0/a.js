const input = " ".repeat(40000);

const start = process.hrtime.bigint();

input.split(/ *, */);

const time = Number(process.hrtime.bigint() - start) / 1e9;

console.log(time > 1 ? "this_is_vulnerable" : "this_is_OK");