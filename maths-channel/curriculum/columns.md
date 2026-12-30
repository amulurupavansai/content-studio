# Curriculum map columns

One row is one lesson, which is one video. Columns, in this order:

| Column | Meaning |
|---|---|
| `id` | `c<class>-<strand>-<nn>`, for example `c1-number-03`. Never reused. |
| `class` | CBSE class, 1 to 12. Engineering maths uses 13 and above. |
| `strand` | `number`, `geometry`, `measure`, `data`, `pattern`, `algebra`, and later strands. |
| `concept` | The one idea the lesson teaches. |
| `ncert_book` | The NCERT textbook the concept comes from. |
| `ncert_chapter` | Chapter number and name in that book. A reference only; books change. |
| `depends_on` | Ids of lessons a child needs first, separated by `;`. Empty if none. |
| `usual_mistake` | The specific error children make on this concept. Kabir makes it in the story. |
| `story_problem` | One sentence: the real-life problem that opens the lesson. Not reused. |
| `status` | `planned`, `scripted`, `checked`, `voiced`, `rendered` or `delivered`. |

Check the file with `python maths-channel/tools/validate_map.py <csv>`. No output means it is clean.
