#!/usr/bin/env python3
"""Break the code or model and require a NEW finding for each mutant's rule
and config. Only the generated FactoryTables.tla is written in the checkout,
and it is restored. Exit 0 only when every break is caught."""
import sys

import check  # noqa: E402  (puts the dispatch scripts on sys.path)
import launch  # noqa: E402
import loop_record  # noqa: E402


def drop_row(key):
    def apply():
        saved = launch.FACTORY_STEPS.pop(key)
        return lambda: launch.FACTORY_STEPS.__setitem__(key, saved)
    return apply


def set_row(key, stages):
    """Add a row, or change the stages of one that exists."""
    def apply():
        missing = object()
        saved = launch.FACTORY_STEPS.get(key, missing)
        launch.FACTORY_STEPS[key] = stages

        def restore():
            if saved is missing:
                del launch.FACTORY_STEPS[key]
            else:
                launch.FACTORY_STEPS[key] = saved
        return restore
    return apply


def drop_edge(frm, to):
    def apply():
        real = loop_record.stage_graph

        def broken(*args, **kwargs):
            graph = real(*args, **kwargs)
            edges = dict(graph.edges)
            edges[frm] = edges[frm] - {to}
            return graph._replace(edges=edges)
        loop_record.stage_graph = broken
        return lambda: setattr(loop_record, 'stage_graph', real)
    return apply


def drop_ticket_label(frm, to):
    def apply():
        real = loop_record.stage_graph

        def broken(*args, **kwargs):
            graph = real(*args, **kwargs)
            labels = dict(graph.ticket_labels)
            del labels[frm, to]
            return graph._replace(ticket_labels=labels)
        loop_record.stage_graph = broken
        return lambda: setattr(loop_record, 'stage_graph', real)
    return apply


def drop_abandon_wildcard():
    real = loop_record.stage_graph

    def broken(*args, **kwargs):
        graph = real(*args, **kwargs)
        return graph._replace(wildcard=graph.wildcard - {'end'})

    loop_record.stage_graph = broken
    return lambda: setattr(loop_record, 'stage_graph', real)


MUTANTS = (
    ('OnGraph', 'factory.yaml loses the wildcard to end used by runner abandon', drop_abandon_wildcard),
    ('OnGraph', 'factory.yaml loses the edge merge-approval -> review', drop_edge('merge-approval', 'review')),
    ('OnGraph', 'factory.yaml loses the edge build -> publish', drop_edge('build', 'publish')),
    ('StartTracked', "FACTORY_STEPS loses ('launch', 'prepare')", drop_row(('launch', 'prepare'))),
    ('StartTracked', "FACTORY_STEPS loses ('startup fallback', 'prepare')",
     drop_row(('startup fallback', 'prepare'))),
    ('StartTracked', "FACTORY_STEPS loses ('startup fallback', 'design')",
     drop_row(('startup fallback', 'design'))),
    ('OnGraph', "FACTORY_STEPS gains ('launch', 'correct'): a restart in a fix round logs correct -> build",
     set_row(('launch', 'correct'), ('build',))),
    # review-start refuses a stage that has no row, so a lost row is not a wrong log; a wrong row is.
    ('ReviewTracked', "FACTORY_STEPS ('review-start', 'build') logs publish, not review",
     set_row(('review-start', 'build'), ('publish',))),
    ('StartTracked', "FACTORY_STEPS loses ('round sent back', 'review')", drop_row(('round sent back', 'review'))),
    ('FixRoundTracked', "FACTORY_STEPS loses ('round', 'review')", drop_row(('round', 'review'))),
    ('StartTracked', "FACTORY_STEPS loses ('after-pick round', 'design')",
     drop_row(('after-pick round', 'design'))),
    ('StartTracked', "FACTORY_STEPS loses ('round', 'try-it')", drop_row(('round', 'try-it'))),
    ('StartTracked', "FACTORY_STEPS loses ('round sent back', 'try-it')", drop_row(('round sent back', 'try-it'))),
    ('PublishTracked', "FACTORY_STEPS loses ('publish', 'build')", drop_row(('publish', 'build'))),
    ('AwaitingTracked', "FACTORY_STEPS loses ('published', 'publish')", drop_row(('published', 'publish'))),
    ('ApprovedTracked', "FACTORY_STEPS loses ('approved', 'merge-approval')",
     drop_row(('approved', 'merge-approval'))),
    ('MergedTracked', "FACTORY_STEPS loses ('merged', 'integrate')", drop_row(('merged', 'integrate'))),
    ('EndTracked', "FACTORY_STEPS loses ('retired', 'close-out')", drop_row(('retired', 'close-out'))),
    ('OnGraph', 'factory.yaml loses the edge review -> close-out', drop_edge('review', 'close-out')),
    ('OnGraph', 'factory.yaml loses the edge review -> prepare', drop_edge('review', 'prepare')),
    ('ResearchPrepareGuarded', 'review -> prepare loses its research label guard', drop_ticket_label('review', 'prepare')),
    ('StartTracked', 'research revision prepare no longer logs prepare',
     drop_row(('prepare research revision', 'review'))),
    ('EndTracked', "FACTORY_STEPS loses ('research accepted', 'review')",
     drop_row(('research accepted', 'review'))),
    ('EndTracked', 'research Accept logs end without close-out', set_row(('research accepted', 'review'), ('end',))),
    ('OnGraph', "FACTORY_STEPS loses ('retired design round', 'prepare')",
     drop_row(('retired design round', 'prepare'))),
)


def retry_off():
    saved = launch.RETRY_UNLOGGED
    launch.RETRY_UNLOGGED = False
    return lambda: setattr(launch, 'RETRY_UNLOGGED', saved)


# A dropped retry shows only after a failed write, so these are checked in OneFault.
FAULT_MUTANTS = (
    ('StartTracked', 'launch.py no longer retries the stages a --self prepare left unlogged', retry_off),
)


def old_restart_guard():
    model = (check.HERE / f'{check.SPEC}.tla').read_text(encoding='utf-8')
    header = '\nRestart ==\n'
    if model.count(header) != 1:
        raise ValueError('expected exactly one Restart action')
    return model.replace(header, header + '  /\\ ~commits\n', 1)


def report_mutant(config, rule, what, new):
    caught = sorted(line for line in new if line.startswith(f'{config} | {rule} |'))
    print(f"{'caught' if caught else 'MISSED'}  {config} {rule}: {what}")
    if caught:
        print(f'        {caught[0]}')
    return not caught


def main():
    known = check.known_findings()
    missed = 0
    cases = [('NoFaults', rule, what, apply) for rule, what, apply in MUTANTS]
    cases += [('OneFault', rule, what, apply) for rule, what, apply in FAULT_MUTANTS]
    try:
        for config, rule, what, apply in cases:
            restore = apply()
            try:
                seen = check.collect(show=lambda line: None)
            finally:
                restore()
            missed += report_mutant(config, rule, what, seen - known)
        seen = check.collect(show=lambda line: None, model=old_restart_guard())
        missed += report_mutant('NoFaults', 'RestartAfterWork', 'Restart requires ~commits again', seen - known)
    finally:
        check.collect(show=lambda line: None)  # put FactoryTables.tla back in step with the code
    return 1 if missed else 0


if __name__ == '__main__':
    sys.exit(main())
