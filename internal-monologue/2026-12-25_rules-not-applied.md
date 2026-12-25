# Rules not applied

- Docs confirm `.bob/rules/*.md` is the correct location; the file is valid.
- Cause: rules are read at task start; `basic_rules.md` was empty then. Fix: start a new task.
