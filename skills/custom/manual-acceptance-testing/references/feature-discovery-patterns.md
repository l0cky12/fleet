# Feature discovery grep patterns (frontend)

When building a manual acceptance checklist, these grep patterns find features fastest.

## By test file (fastest signal)
```
# All test files = declared features
find src -name '*.test.*' | sort

# Count tests per file (larger = more complex feature)
find src -name '*.test.*' -exec wc -l {} + | sort -rn | head
```

## By component imports (UI features)
```
# What views/screens exist
grep -rn 'import.*from.*ui/' src/ui/*.tsx | grep -v test

# What feature modules are wired in
grep -rn 'from.*hermes/' src/ui --include='*.tsx' --include='*.ts' | grep -v test | cut -d'/' -f2- | sort -u
```

## By model types (all features the data layer supports)
```
grep -E 'export (type|interface|const)' src/hermes/model.ts
```

## By event handlers (user actions that do something)
```
grep -nE '(onClick|onSubmit|onDrag|onDrop|onChange|onKeyDown|onPaste)' src/ui/*.tsx | grep -v test
```

## Full-file type search
```
# All top-level exports in a module = public API
grep -n '^export' src/hermes/transport.ts

# All routes / screens
grep -rn "route\\|Route\\|navigate\\|screen" src/ui --include='*.tsx' | grep -v test | head -20
```

## Check for common requested features
```
# Paste support
grep -rn 'paste' src/ --include='*.ts*' -l

# Attachments
grep -rn 'attach' src/ --include='*.ts*' -l

# Search
grep -rn 'search' src/ --include='*.ts*' -l | grep -v node_modules | grep -v '.d.ts'

# Email/notifications
grep -rn 'email\\|mail\\|notif' src/ --include='*.ts*' -l | grep -v node_modules | grep -v '.d.ts'

# Export/share
grep -rn 'export\\|download' src/ --include='*.ts*' -l | grep -v node_modules | grep -v '.d.ts'
```
