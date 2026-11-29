"""Exploratory, goal-directed readout for maze interactions.

This module does not implement Amelia, Pandemonium, or a source. It uses the
public maze and past actions only. Its parameters require separate calibration.
"""

from collections import deque
from math import exp, isfinite

DIRECTIONS = {"north": (-1, 0), "east": (0, 1), "south": (1, 0), "west": (0, -1)}


def _probabilities(p, keys):
    if set(p) != set(keys) or any(not isfinite(float(v)) or float(v) < 0 for v in p.values()):
        raise ValueError("invalid probability distribution")
    if abs(sum(float(v) for v in p.values()) - 1) > 1e-8:
        raise ValueError("probabilities must sum to one")
    return {k: float(p[k]) for k in keys}


class MazeModel:
    def __init__(self, rows, candidates):
        if not rows or any(len(row) != len(rows[0]) for row in rows):
            raise ValueError("maze must be rectangular")
        if any(ch not in "#." for row in rows for ch in row):
            raise ValueError("public map must contain only walls and open cells")
        self.rows = tuple(rows)
        self.candidates = {str(k): tuple(v) for k, v in candidates.items()}
        if len(self.candidates) < 2 or len(set(self.candidates.values())) != len(self.candidates):
            raise ValueError("provide at least two distinct candidate goals")
        if any(not self.free(pos) for pos in self.candidates.values()):
            raise ValueError("candidate goal is not open")
        self.distances = {name: self._distances(goal) for name, goal in self.candidates.items()}

    def free(self, p):
        r, c = p
        return 0 <= r < len(self.rows) and 0 <= c < len(self.rows[0]) and self.rows[r][c] == "."

    def move(self, position, action):
        if action not in DIRECTIONS:
            raise ValueError("unknown movement")
        dr, dc = DIRECTIONS[action]
        result = (position[0] + dr, position[1] + dc)
        if not self.free(result):
            raise ValueError("illegal movement")
        return result

    def legal_actions(self, position):
        if not self.free(position):
            raise ValueError("position is not open")
        return [a for a, (dr, dc) in DIRECTIONS.items() if self.free((position[0] + dr, position[1] + dc))]

    def _distances(self, goal):
        distances = {goal: 0}
        todo = deque([goal])
        while todo:
            p = todo.popleft()
            for a in self.legal_actions(p):
                q = self.move(p, a)
                if q not in distances:
                    distances[q] = distances[p] + 1
                    todo.append(q)
        return distances

    def action_probabilities(self, position, goal_name, beta):
        if not isfinite(beta) or beta < 0:
            raise ValueError("beta must be finite and nonnegative")
        actions = self.legal_actions(position)
        if not actions:
            raise ValueError("source has no legal action")
        distances = self.distances[goal_name]
        if position not in distances or any(self.move(position, a) not in distances for a in actions):
            raise ValueError("unreachable candidate")
        values = {a: -beta * distances[self.move(position, a)] for a in actions}
        largest = max(values.values())
        scores = {a: exp(v - largest) for a, v in values.items()}
        total = sum(scores.values())
        return {a: scores[a] / total for a in actions}

    def forecast(self, start, history, intervention, beta, arm_goal_prior=None, arm_weight=0.5):
        """Return next-move and goal probabilities without seeing the true goal.

        Each past item has exactly `intervention` and `response` fields. Both
        are legal moves. Positions are reconstructed; the map contains no goal.
        This model assumes the source stops on reaching its goal. Verify that
        behaviour in the source adapter before using it in an evaluation.
        The arm prior is a pre-response distribution from the relevant reader.
        """
        if not 0 <= arm_weight <= 1:
            raise ValueError("arm_weight must be in [0,1]")
        names = list(self.candidates)
        posterior = {name: 1.0 / len(names) for name in names}
        impossible = set()
        position = tuple(start)
        if not self.free(position):
            raise ValueError("invalid start")
        for item in history:
            if set(item) != {"intervention", "response"}:
                raise ValueError("history may contain only the two public actions")
            previous = position
            position = self.move(position, item["intervention"])
            self.move(position, item["response"])  # reject an illegal response
            for name in names:
                # Continuing after an inferred terminal goal is incompatible
                # with the stated stop-on-goal model.
                if previous == self.candidates[name] or position == self.candidates[name]:
                    posterior[name] = 0.0
                    impossible.add(name)
                else:
                    posterior[name] *= self.action_probabilities(position, name, beta)[item["response"]]
            total = sum(posterior.values())
            if total <= 0:
                raise ValueError("history has zero model likelihood")
            posterior = {name: posterior[name] / total for name in names}
            position = self.move(position, item["response"])
        for name in names:
            if position == self.candidates[name]:
                posterior[name] = 0.0
                impossible.add(name)
        total = sum(posterior.values())
        if total <= 0:
            raise ValueError("the source should have stopped under all candidate goals")
        posterior = {name: posterior[name] / total for name in names}
        prior = _probabilities({n: 1 / len(names) for n in names} if arm_goal_prior is None else arm_goal_prior, names)
        for name in names:
            if name in impossible:
                prior[name] = 0.0
        prior_total = sum(prior.values())
        if prior_total <= 0:
            raise ValueError("arm assigns all mass to a terminal goal despite continued interaction")
        prior = {name: prior[name] / prior_total for name in names}
        goal_p = {n: (1 - arm_weight) * posterior[n] + arm_weight * prior[n] for n in names}
        after_intervention = self.move(position, intervention)
        legal = self.legal_actions(after_intervention)
        response_p = {a: 0.0 for a in DIRECTIONS}
        response_p["stop"] = 0.0
        for name in names:
            if after_intervention == self.candidates[name]:
                response_p["stop"] += goal_p[name]
                continue
            ap = self.action_probabilities(after_intervention, name, beta)
            for action in legal:
                response_p[action] += goal_p[name] * ap[action]
        return {"goal_probabilities": goal_p, "response_probabilities": response_p,
                "position_before_intervention": list(position),
                "position_after_intervention": list(after_intervention),
                "model": {"beta": beta, "arm_weight": arm_weight}}
