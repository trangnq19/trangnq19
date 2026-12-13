// node --experimental-strip-types examples/cube/demo.ts
import { readFileSync } from "node:fs";
import { cubeLookup, type Cube } from "./cubeLookup.ts";

const cube: Cube = JSON.parse(readFileSync(new URL("./cube.json", import.meta.url), "utf8"));

const show = (label: string, r: ReturnType<typeof cubeLookup>) =>
  console.log(label.padEnd(44), r.ok ? r.value : `(${r.reason})`);

show("users, June", cubeLookup(cube, "users", { month: "2025-06" }));
show("users, June, wallet", cubeLookup(cube, "users", { month: "2025-06" }, [{ dim: "rail", in: ["wallet"] }]));
show("amount, June + July", cubeLookup(cube, "amount", {}, [{ dim: "month", in: ["2025-06", "2025-07"] }]));
show("users, June + July", cubeLookup(cube, "users", {}, [{ dim: "month", in: ["2025-06", "2025-07"] }]));
show("users, all except promo", cubeLookup(cube, "users", {}, [{ dim: "program", notIn: ["promo"] }]));
show("users, month x rail x segment x program", cubeLookup(cube, "users",
  { month: "2025-06", rail: "bank", segment: "new", program: "none" }));
