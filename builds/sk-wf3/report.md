# sk-wf3 — No change needed; ticket can close

Installed docket accepts one Before shared by Blue and Red when filed once for `badge`, exactly as `skills/to-tickets/SKILL.md:21–22` instructs. Filing Before twice fails even with different files. The rule is once per change, not one Before file per option. No wording change, test sessions, terminals to retire or commits. Coordinator to close sk-wf3.

## Scratch evidence

`docket question new --help`: “Give before once per change, before its after in evidence.” `docket --skill`: “Give before once per change, shared across options.” Only scratch questions; URLs are fixtures for CLI validation, not published images.

Setup (mktemp returned `/tmp/tmp.ZoiNp2k5LY`):

```bash
mktemp -d
cd /tmp/tmp.ZoiNp2k5LY && git init -q
export HOME=$PWD XDG_CONFIG_HOME=$PWD/config XDG_DATA_HOME=$PWD/data
git remote add origin https://github.com/example/demo.git && docket init --prefix demo
for case in shared repeated distinct; do
docket new "Badge $case" --labels design --body '## For you
Choose a badge color.
## Why now
The badge lacks contrast.
## Touches
Badge color.
## Leaves alone
Layout.
## How to check
Compare badge mockups.
## Risk or cost
Contrast may drop.
## Visual change
Yes' | python3 -c 'import sys,json;print(json.load(sys.stdin)["id"])'
done
```

```text
{"created":["tickets/","docket.toml"],"prefix":"demo"}
demo-qkl
demo-t9d
demo-7ya
```

Commands (substitute newly generated ticket IDs on replay):

```bash
cd /tmp/tmp.ZoiNp2k5LY && export HOME=$PWD XDG_CONFIG_HOME=$PWD/config XDG_DATA_HOME=$PWD/data
probe() {
  base=https://github.com/example/demo/blob/0123456789abcdef0123456789abcdef01234567/$1/badge
  old=$base/old.png?raw=true; blue=$base/blue.png?raw=true; red=$base/red.png?raw=true; other=$base/other.png?raw=true
  extra=(); side=''
  case $2 in
    repeated) side="\"before\":\"$old\",";;
    distinct) side="\"before\":\"$other\","; extra=(--evidence "$other");;
  esac
  docket question new --ticket "$1" --kind design --title 'Badge color' --ask 'Which badge mockup?' --option Blue --option Red --option Neither --recommend Blue --design-options "{\"Blue\":{\"badge\":{\"before\":\"$old\",\"after\":\"$blue\"}},\"Red\":{\"badge\":{${side}\"after\":\"$red\"}},\"Neither\":{}}" --evidence "$old" --evidence "$blue" "${extra[@]}" --evidence "$red"
  echo "exit=$?"
}
probe demo-qkl shared
probe demo-t9d repeated
probe demo-7ya distinct
```

```text
{"id":"demo-q-51cf9d8b5c259989","ticket":"demo-qkl","title":"Badge color","kind":"design","options":["Blue","Red","Neither"],"design_options":{"Blue":{"badge":{"after":"https://github.com/example/demo/blob/0123456789abcdef0123456789abcdef01234567/demo-qkl/badge/blue.png?raw=true","before":"https://github.com/example/demo/blob/0123456789abcdef0123456789abcdef01234567/demo-qkl/badge/old.png?raw=true"}},"Red":{"badge":{"after":"https://github.com/example/demo/blob/0123456789abcdef0123456789abcdef01234567/demo-qkl/badge/red.png?raw=true"}},"Neither":{}},"recommendation":"Blue","asked_by":{"name":"ownimages","address":"t24y"},"status":"open","created":"2026-12-15T19:18:19.677064821Z","answered":null,"answer":null,"ask":"Which badge mockup?","evidence":["https://github.com/example/demo/blob/0123456789abcdef0123456789abcdef01234567/demo-qkl/badge/old.png?raw=true","https://github.com/example/demo/blob/0123456789abcdef0123456789abcdef01234567/demo-qkl/badge/blue.png?raw=true","https://github.com/example/demo/blob/0123456789abcdef0123456789abcdef01234567/demo-qkl/badge/red.png?raw=true"],"history":[],"pull":null}
exit=0
this repo is not in the owner's docket config; the window will not show this; run docket repo request
error: /tmp/tmp.ZoiNp2k5LY/.git/docket/questions/demo-q-ba1142c2ba578560.md: file before once per change
Usage: docket question new [options]
Try: docket question new --help
exit=2
error: /tmp/tmp.ZoiNp2k5LY/.git/docket/questions/demo-q-296da1fc0bffae2b.md: file before once per change
Usage: docket question new [options]
Try: docket question new --help
exit=2
```

## Standards

`5f90882544c9eac81da9d128280d1143827d2831...HEAD` empty; no diff to review. No fixed or open findings. Pre-existing untracked `.pi/` only.

## Spec

Shared named-side proposal accepted. Brief’s no-change branch applies; no baseline or after runs required. No fixed or open findings.

## Risk

No persistence, wire, API, config or concurrency changes. No fixed or open findings.

## Final gates

- `nice -n 19 python3 scripts/check.py`: 68 skills, always-on ~2469/2500 tokens, 0 errors
- `nice -n 19 python3 -m unittest discover -s skills/dispatch/scripts`: Ran 263 tests in 106.323s — OK
- `git diff --check 5f90882544c9eac81da9d128280d1143827d2831`: clean
- Main checkout `docket check`: `{"valid":true,"errors":[],"legacy_skipped":28}`
