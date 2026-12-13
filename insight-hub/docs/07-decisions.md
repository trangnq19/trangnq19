# 7. Decisions and trade-offs

| Decision | Chosen | Rejected | Cost accepted |
|---|---|---|---|
| Where numbers are computed | Once a day, in the warehouse, shipped with the app | Live queries per viewer | Numbers are one day old |
| Unknown combinations | Show "no number" | Estimate from fixed shares | Some pivots return blanks |
| Cube depth | K = 3 | All combinations | 4-dimension pivots unavailable |
| Distinct users over any range | HyperLogLog sketches | Pre-computing every date pair; live queries | Small approximation error (under 1%), labeled on screen |
| Averages | Store sum and count | Store the average | Two fields instead of one |
| LLM answering metric questions | LLM reads pre-computed, checked numbers through tools | LLM writes SQL on demand | The assistant can only answer what the cubes contain |
| Deploy on a failed check | Stop, keep yesterday's build | Ship with a warning | A morning without fresh numbers |
| Data and code | One build ships both | Data served from a separate API | Every data refresh is a deploy |
| Assistant permissions | Call the app API with the asker's token | A service account for the assistant | Each user must authorize the assistant once |
