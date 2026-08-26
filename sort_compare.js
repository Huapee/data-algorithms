/**
 * Sorting in JavaScript — companion to sorting.html §11
 * ====================================================
 *
 *     node sort_compare.js
 *
 * Same algorithm as Python (both V8 and CPython run Timsort), completely
 * different API. Every surprise below is real, current, and specified.
 */

const line = "-".repeat(70);

// ---------------------------------------------------------------------------
// 1. The default comparator stringifies EVERYTHING
// ---------------------------------------------------------------------------
console.log(line);
console.log("1. THE DEFAULT COMPARATOR");
console.log(line);
const nums = [10, 9, 80, 1, 700];
console.log("  input                    ", JSON.stringify(nums));
console.log("  .sort()                  ", JSON.stringify([...nums].sort()),
            "  <- WRONG: compared as strings");
console.log("  .sort((a, b) => a - b)   ", JSON.stringify([...nums].sort((a, b) => a - b)),
            "  <- correct");
console.log('  Because "10" < "9" is true. Always pass a comparator for numbers.\n');

// ---------------------------------------------------------------------------
// 2. Mutation and the return value
// ---------------------------------------------------------------------------
console.log(line);
console.log("2. MUTATION");
console.log(line);
const original = [3, 1, 2];
const returned = original.sort((a, b) => a - b);
console.log("  original after .sort()   ", JSON.stringify(original), "<- mutated in place");
console.log("  .sort() returned         ", JSON.stringify(returned), "<- the SAME array");
console.log("  returned === original    ", returned === original,
            "   (Python returns None here)");
console.log("  toSorted()  [ES2023]     ", JSON.stringify([3, 1, 2].toSorted((a, b) => a - b)),
            "<- non-mutating copy");
console.log("  [...arr].sort()          ", JSON.stringify([...[3, 1, 2]].sort((a, b) => a - b)),
            "<- the pre-ES2023 idiom\n");

// ---------------------------------------------------------------------------
// 3. Comparator vs key= — how often each is called
// ---------------------------------------------------------------------------
console.log(line);
console.log("3. COMPARATOR CALL COUNT");
console.log(line);
const n = 1000;
const randoms = Array.from({ length: n }, () => Math.random());
let calls = 0;
[...randoms].sort((a, b) => { calls += 1; return a - b; });
console.log(`  n = ${n}`);
console.log(`  comparator called        ${calls.toLocaleString()} times  (~${(calls / n).toFixed(1)} per item)`);
console.log(`  Python's key= is called  ${n.toLocaleString()} times  (exactly 1 per item)`);
console.log("\n  So an EXPENSIVE key costs ~8x more in JS unless you decorate by hand:");
console.log("    files.map(f => [cost(f), f])");
console.log("         .sort((a, b) => a[0] - b[0])");
console.log("         .map(pair => pair[1]);\n");

// ---------------------------------------------------------------------------
// 4. Multi-key sorting: the || chain
// ---------------------------------------------------------------------------
console.log(line);
console.log("4. MULTI-KEY SORTING");
console.log(line);
const people = [
  { name: "Ada", dept: "eng", salary: 120 },
  { name: "Bo",  dept: "art", salary: 90  },
  { name: "Cy",  dept: "eng", salary: 140 },
  { name: "Dee", dept: "art", salary: 90  },
];
const sorted = [...people].sort((x, y) =>
  x.dept.localeCompare(y.dept)      // then, if equal (0 is falsy)...
  || y.salary - x.salary            // ...descending salary, then...
  || x.name.localeCompare(y.name)); // ...name
console.log("  by dept, salary desc, name:");
for (const p of sorted) console.log(`    ${p.dept}  ${p.salary}  ${p.name}`);
console.log("\n  The || chain works because a comparator returning 0 is falsy.");
console.log("  Python writes the same thing as a tuple key:");
console.log("    key=lambda p: (p.dept, -p.salary, p.name)\n");

// ---------------------------------------------------------------------------
// 5. undefined is not sorted — it is relocated
// ---------------------------------------------------------------------------
console.log(line);
console.log("5. undefined AND HOLES");
console.log(line);
let seen = 0;
const withUndef = [3, undefined, 1].sort((a, b) => { seen += 1; return a - b; });
console.log("  [3, undefined, 1].sort() ", JSON.stringify(withUndef),
            " (null in JSON = undefined)");
console.log(`  comparator calls         ${seen}  <- never called on undefined at all`);
console.log("  undefined is moved to the end BEFORE sorting, so your comparator");
console.log("  cannot control it. Array holes go after that. Python raises a");
console.log("  TypeError on [3, None, 1] instead — loud beats silent.\n");

// ---------------------------------------------------------------------------
// 6. Strings: code units vs locale
// ---------------------------------------------------------------------------
console.log(line);
console.log("6. STRING ORDER");
console.log(line);
const words = ["banana", "Apple", "cherry", "Ärger"];
console.log("  .sort()                  ", JSON.stringify([...words].sort()));
console.log("     ^ UTF-16 code units: every uppercase letter precedes every");
console.log("       lowercase one, and accented letters land past 'z'.");
console.log("  localeCompare            ",
            JSON.stringify([...words].sort((a, b) => a.localeCompare(b))));
console.log("     ^ what a human expects. Python has the same code-point default");
console.log("       but NO built-in equivalent — you need locale.strxfrm or PyICU.\n");

// ---------------------------------------------------------------------------
// 7. Stability
// ---------------------------------------------------------------------------
console.log(line);
console.log("7. STABILITY");
console.log(line);
const records = [["Ada", "B"], ["Bo", "A"], ["Cy", "B"],
                 ["Dee", "A"], ["Eli", "B"], ["Fay", "A"]];
const byGrade = [...records].sort((x, y) =>
  x[1] < y[1] ? -1 : x[1] > y[1] ? 1 : 0);
console.log("  sorted by grade only     ", JSON.stringify(byGrade.map(r => r[0])));
console.log("  Bo before Dee before Fay — original order preserved among ties.");
console.log("  Guaranteed by the spec since ES2019. Before that, V8 was stable");
console.log("  only for arrays of 10 or fewer elements.");
