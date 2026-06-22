from src.agents.runner import run_agent

def test_grc():
    out = run_agent('collect evidence')
    assert 'evidence' in out['answer'].lower()
