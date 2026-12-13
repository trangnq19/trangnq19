/**
 * Read a number from a pre-computed cube without ever adding distinct counts.
 *
 * The cube format is the one written by build_cube.py:
 *   cells[key][coords] = { measure: value }
 *   key    = sorted dimension names joined by "|"  ("__total__" for none)
 *   coords = sorted "dim=value" pairs joined by "|" ("*" for none)
 */

export interface Cube {
  dimensions: string[];
  k: number;
  measures: Record<string, { additive: boolean }>;
  cells: Record<string, Record<string, Record<string, number>>>;
}

/** A filter keeps one or more values of a dimension, or excludes values. */
export type Filter =
  | { dim: string; in: string[] }
  | { dim: string; notIn: string[] };

export type Lookup =
  | { ok: true; value: number }
  | { ok: false; reason: string };

/**
 * @param fixed   dimensions on rows/columns, with the value of the cell being drawn
 * @param filters dimensions used only to filter
 */
export function cubeLookup(
  cube: Cube,
  measure: string,
  fixed: Record<string, string>,
  filters: Filter[] = [],
): Lookup {
  const spec = cube.measures[measure];
  if (!spec) return { ok: false, reason: `unknown measure ${measure}` };

  // Rule 5: "not in" on a distinct count would need subtraction.
  for (const f of filters) {
    if ("notIn" in f && !spec.additive) {
      return { ok: false, reason: `cannot exclude values of ${f.dim} for a distinct count` };
    }
  }

  // Expand filters into the list of coordinate sets to read.
  let combos: Record<string, string>[] = [{ ...fixed }];
  for (const f of filters) {
    const values = "in" in f ? f.in : allValues(cube, f.dim).filter((v) => !f.notIn.includes(v));
    // Rule 4: several values of a non-additive measure cannot be merged.
    if (values.length > 1 && !spec.additive) {
      return { ok: false, reason: `cannot merge several ${f.dim} values for a distinct count` };
    }
    combos = combos.flatMap((c) => values.map((v) => ({ ...c, [f.dim]: v })));
  }

  // Rule 1: the key is the sorted set of dimensions in play.
  const dims = Object.keys(combos[0]).sort();
  // Rule 2: deeper than K means the combination was never computed.
  if (dims.length > cube.k) {
    return { ok: false, reason: `no number: ${dims.length} dimensions, cube depth is ${cube.k}` };
  }
  const key = dims.join("|") || "__total__";
  const table = cube.cells[key];
  if (!table) return { ok: false, reason: `no number for ${key}` };

  // Rule 3: read the exact cell(s). Summing happens only for additive measures.
  let total = 0;
  for (const c of combos) {
    const coords = dims.map((d) => `${d}=${c[d]}`).join("|") || "*";
    total += table[coords]?.[measure] ?? 0;
  }
  return { ok: true, value: total };
}

function allValues(cube: Cube, dim: string): string[] {
  return Object.keys(cube.cells[dim] ?? {}).map((c) => c.split("=")[1]);
}
