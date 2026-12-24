"""A fixed model set for tests of fallback, step-up and stuck rounds, independent of the shipped settings."""
import re


WORKERS = {
    'answerer': 'anthropic/claude-opus-5-5',
    'briefer': 'anthropic/claude-opus-5-5',
    'builder': 'anthropic/claude-haiku-5-5',
    'follow-up': 'anthropic/claude-opus-5-5',
    'presenter': 'anthropic/claude-haiku-5-5',
    'recovery': 'anthropic/claude-opus-5-5',
    'reviewer': 'anthropic/claude-opus-5-5',
    'writer': 'anthropic/claude-haiku-5-5',
}
MODELS = '''  models:
    fallback:
      - harness: pi
        model: anthropic/claude-haiku-5-5
      - harness: pi
        model: anthropic/claude-sonnet-5-5
      - harness: pi
        model: anthropic/claude-opus-5-5
      - harness: pi
        model: openai-codex/gpt-6.2-sol
      - harness: claude
        model: claude-haiku-5-5
      - harness: claude
        model: claude-sonnet-5-5
    complexSlice:
      harness: pi
      model: anthropic/claude-opus-5-5
      fallback:
        harness: pi
        model: openai-codex/gpt-6.3-astra
      when: Open design, state machine design, migrations on shared data, unknown-cause bugs across layers, permissions or brand scope, or money or metric logic.
    stepUp:
      from:
        harness: pi
        model: openai-codex/gpt-6.2-sol
      to:
        harness: pi
        model: openai-codex/gpt-6.3-astra
      atFixRound: 2
      note: A build on the cheaper tier moves up on its second fix round rather than spending more rounds there.
    stuckReview:
      afterFixRounds: 3
      harness: pi
      selector: newest fable from pi --list-models fable
    explicitOverride: An explicit --model flag overrides one launch.
'''


def use_test_models(factory):
    """Point a copied factory at the fixed set."""
    path = factory / 'factory.yaml'
    text = path.read_text()
    start, end = text.index('  models:\n    fallback:\n'), text.index('  stageEvents:\n')
    path.write_text(text[:start] + MODELS + text[end:])
    for name, model in WORKERS.items():
        path = factory / 'workers' / name / 'worker.md'
        text = re.sub(r'(?m)^  type: .*$', '  type: pi', path.read_text(), count=1)
        path.write_text(re.sub(r'(?m)^  model: .*$', f'  model: {model}', text, count=1))
