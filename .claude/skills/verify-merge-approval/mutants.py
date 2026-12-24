#!/usr/bin/env python3
"""Show that every rule can fail: load the code with one check removed, in memory,
and require check.py to report that rule broken. No file is written.
Exit 0 only when every break is caught."""
import argparse
import sys

import check
import world as w

C, H = 'closeout.py', 'merge-approval.py'
# rule, file, what the break is, exact source text, replacement
MUTANTS = (
    ('VerifiedPin', C, 'require_approval no longer compares docket\'s head with gh pr view\'s head',
     "            and record['head'] == view['headRefOid']\n", ''),
    ('VerifiedPin', C, 'require_approval no longer compares the listed head with gh pr view\'s head',
     "        require(listed_head == view['headRefOid'], 'head changed; review and publish again')\n", ''),
    ('VerifiedPin', C, 'require_approval no longer needs approved true and an allowed reason',
     "            and record['approved'] is True and record['reason'] in allowed, need)", ', need)'),
    ('VerifiedPin', C, 'approved no longer needs passing PR checks',
     "        require(checks_pass, 'PR checks missing, pending or failed')", '        pass'),
    ('VerifiedPin', C, 'approved <ticket> no longer reads gates.json',
     '            require_gates(a, listed_head)', '            pass'),
    ('VerifiedPin', C, 'require_approval no longer checks the base branch',
     "view['state'] == 'OPEN' and view['baseRefName'] == a.base", "view['state'] == 'OPEN'"),
    ('VerifiedPin', C, 'require_approval no longer checks that gh pr view says the pull request is open',
     "view['state'] == 'OPEN' and view['baseRefName'] == a.base", "view['baseRefName'] == a.base"),
    ('VerifiedPin', C, 'the printed command loses --match-head-commit',
     " --match-head-commit {record['head']}\"", '"'),
    ('VerifiedPin', C, 'the printed command pins the full URL as the repo',
     "--repo {repo} --match-head-commit", "--repo {url} --match-head-commit"),
    ('ApprovedMerge', H, 'the guard no longer compares docket\'s head with the pin',
     "    if record['head'] != pin:", '    if False:'),
    ('ApprovedMerge', H, 'the guard no longer needs approved true and an allowed reason',
     "    if record['approved'] is not True or ", '    if False and '),
    ('ExactRecord', C, 'require_approval no longer checks version',
     "            and type(record['version']) is int and record['version'] == 1 and record['pull'] == url\n",
     "            and record['pull'] == url\n"),
    ('ExactRecord', C, 'require_approval takes records with extra fields',
     "record.keys() - optional == required", "record.keys() >= required"),
    ('ExactRecord', C, 'require_approval takes approval_carried without a valid approved_head',
     "        require(isinstance(source, str) and re.fullmatch('[0-9a-f]{40}', source), need)\n", ''),
    ('ExactRecord', C, 'require_approval trusts approval_carried at another head',
     "and record['head'] == view['headRefOid']", "and (carried or record['head'] == view['headRefOid'])"),
    ('ExactRecord', C, 'require_approval takes an owner timestamp on verdicts without Approve',
     "        require(at is None, need)\n", ''),
    ('ExactRecord', C, 'require_approval takes a typed verdict at a different head',
     "and record['head'] == view['headRefOid']",
     "and (record['reason'] in TYPED_REASONS or record['head'] == view['headRefOid'])"),
    ('ExactRecord', C, 'require_approval takes an unknown type reason',
     "record['reason'] in allowed, need)", "record['reason'] in (*allowed, 'type_unknown'), need)"),
    ('ExactRecord', C, 'require_approval takes any reason with approved true',
     "record['reason'] in allowed, need)", "True, need)"),
    ('ExactRecord', H, 'the guard takes a docket-allowed verdict with approved_at set',
     "    if docket_allowed and record.get('approved_at') is not None:", '    if False:'),
    ('ExactRecord', H, 'the guard takes version true',
     "type(record['version']) is not int or ", ''),
    ('ExactRecord', H, 'the guard no longer validates approved_at',
     " or not valid_approved_at(record.get('approved_at'))", ''),
    ('ExactGates', C, 'gate_record no longer compares tip with the head',
     "record.get('tip') == head\n            and ", ''),
    ('ExactGates', C, 'gate_record takes a failed gate',
     "type(g.get('exit')) is int and g['exit'] == 0", "type(g.get('exit')) is int"),
    ('ExactGates', C, 'gate_record takes a reused receipt with no documents when the trees match',
     "if tested != head and 'documents' not in record:", 'if False:'),
    ('ExactGates', C, 'gate_record takes tree differences outside the recorded documents',
     "require(set(tested_diff('.', record, head)) <= set(documents), retry)", 'pass'),
    ('ChecksPass', C, 'passing takes a check run that has not finished',
     "check['status'] == 'COMPLETED' and ", ''),
    ('ChecksPass', C, 'passing takes any commit status',
     "    return check.get('state') == 'SUCCESS'", "    return 'state' in check"),
)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--hook', default=w.HOOK, help='the merge-approval.py to mutate')
    args = parser.parse_args()
    missed = 0
    for rule, name, what, old, new in MUTANTS:
        try:
            closeout = w.load_closeout(edit=(old, new) if name == C else None)
            hook = w.load_hook(args.hook, edit=(old, new) if name == H else None)
            done = check.collect(closeout, hook, rules=(rule,))
            caught = sorted(problem for found, problem in done.found if found == rule)
        except w.Unmodelled as exc:
            print(f'MISSED  {rule}: {name}: {what}\n        could not run: {exc}')
            missed += 1
            continue
        missed += not caught
        print(f"{'caught' if caught else 'MISSED'}  {rule}: {name}: {what}")
        if caught:
            print(f'        {check.plain(caught[0])[:150]}')
    return 1 if missed else 0


if __name__ == '__main__':
    sys.exit(main())
