"""Source-side Jevon adapter; not a tablet bridge or a research result.

Run with the separately pinned Jevon code on PYTHONPATH and a verified model.
This in-process prototype is not a privacy boundary. A real experiment needs
an independently isolated source service and an audited tablet adapter.
"""

from pathlib import Path
import hashlib

EXPECTED_WEIGHTS = "42940a69544849f3e846f3e2119e3b01e769ba10ee1e21e68cd69203cfa4d64f"


def load_runner(checkpoint_dir):
    import torch
    from jevon.inference import JevonRunner
    weights = Path(checkpoint_dir) / "balanced.pt"
    h = hashlib.sha256()
    with weights.open("rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)
    if h.hexdigest() != EXPECTED_WEIGHTS:
        raise ValueError("Jevon checkpoint does not match the pinned digest")
    torch.set_num_threads(1)
    return JevonRunner(str(checkpoint_dir), device="cpu", weights="balanced.pt")


class JevonSource:
    def __init__(self, runner, maze_state):
        self._runner = runner
        self._state = maze_state.clone()

    def clone(self):
        return JevonSource(self._runner, self._state)

    def public_board(self):
        s = self._state
        return {"rows": ["".join("#" if (r, c) in s.walls else "." for c in range(s.size))
                         for r in range(s.size)], "position": list(s.position),
                "topology": s.topology, "size": s.size}

    def intervene(self, action):
        import torch
        from jevon.inference import maze_state_sample
        s = self._state
        if s.solved():
            raise ValueError("episode already reached its goal")
        if action not in s.legal_actions():
            raise ValueError("illegal intervention")
        before = list(s.position)
        s.step(action)
        after_intervention = list(s.position)
        legal = s.legal_actions()
        public = {"intervention": action, "position_before": before,
                  "position_after_intervention": after_intervention, "legal_actions": legal}
        if s.solved():
            return {"public": {**public, "status": "terminal", "response": "stop",
                               "position_after_response": after_intervention}, "source_diagnostics": None}
        if len(legal) < 2:
            # Jevon does not provide an action answer at a single-exit state.
            # Do not silently fill it in and call it a model response.
            return {"public": {**public, "status": "no_model_choice", "response": None,
                               "position_after_response": after_intervention}, "source_diagnostics": None}
        sample = maze_state_sample(s, uid="source-interaction")
        sample.questions = [question for question in sample.questions if question.name == "action"]
        if len(sample.questions) != 1:
            raise ValueError("source returned no unique action question")
        # The source sees its actual target. The separately computed oracle
        # answer labels are not needed for inference and are cleared.
        sample.questions[0].probs = [0.0] * len(sample.questions[0].probs)
        with torch.inference_mode():
            answers = self._runner.answer([sample])
        if len(answers) != 1:
            raise ValueError("source returned no unique model answer")
        answer = answers[0]
        choice = answer["choice"]
        if choice not in legal or not s.step(choice):
            raise ValueError("source response is illegal")
        return {"public": {**public, "status": "model_choice", "response": choice,
                           "position_after_response": list(s.position)},
                "source_diagnostics": {"probabilities": answer["probabilities"]}}
