"""Source- and state-conditioned Subdecadence, using the project's 45 names.

The scoring and pylon order follow the preserved 16 November 2026 Amelia
Subdecadence implementation. The deterministic receipt is a new, explicitly
declared coupling from acoustic features and Amelia's immediately prior state.
"""
import hashlib
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'pandemonium'))
import pandemonium

PYLONS = ('FAR_FUTURE', 'DESTRUCTIVE_INFLUENCES', 'CREATIVE_POWER',
          'MEMORIES_AND_DREAMS', 'DEEP_PAST')
SUITS = ('clubs', 'diamonds', 'hearts', 'spades')
RANKS = ('Q', 'A', '2', '3', '4', '5', '6', '7', '8', '9')


def canonical(x):
    return json.dumps(x, sort_keys=True, separators=(',', ':'), allow_nan=False)


def digest(x):
    return hashlib.sha256(canonical(x).encode()).hexdigest()


def shuffled_deck(material):
    deck = [{'card_id': suit + '-' + rank, 'suit': suit, 'rank': rank, 'value': value}
            for suit in SUITS for value, rank in enumerate(RANKS)]
    # The receipt is deterministic and conditionally depends on both the
    # source features and Amelia's previous state, not on a name or annotation.
    receipt = hashlib.shake_256(canonical(material).encode()).digest(1024)
    pos = 0
    def below(limit):
        nonlocal pos
        cutoff = (2**32 // limit) * limit
        while pos + 4 <= len(receipt):
            word = int.from_bytes(receipt[pos:pos+4], 'big')
            pos += 4
            if word < cutoff: return word % limit
        raise ValueError('shuffle receipt exhausted')
    for i in range(len(deck)-1, 0, -1):
        j = below(i+1)
        deck[i], deck[j] = deck[j], deck[i]
    return deck, hashlib.sha256(receipt).hexdigest()


def deal(material):
    deck, receipt_sha = shuffled_deck(material)
    cumulative, aeons = 0, []
    while len(deck) >= 10:
        hand = [{**deck.pop(0), 'pylon': pylon} for pylon in PYLONS]
        cross = [deck.pop(0) for _ in range(5)]
        available, pairs, unpaired_cross = list(hand), [], []
        for card in cross:
            index = next((i for i, a in enumerate(available) if a['value'] + card['value'] == 9), None)
            if index is None:
                unpaired_cross.append(card)
            else:
                left = available.pop(index)
                pairs.append({'set1_card_id': left['card_id'], 'set2_card_id': card['card_id'],
                              'pylon': left['pylon'], 'from_zone': left['value'], 'to_zone': card['value'],
                              'score': abs(left['value'] - card['value'])})
        pair_total = sum(x['score'] for x in pairs)
        penalty = sum(x['value'] for x in available)
        score = pair_total - penalty
        cumulative += score
        aeons.append({'index': len(aeons)+1, 'set1': hand, 'set2': cross, 'pairs': pairs,
                      'unmatched_set1': available, 'unmatched_set2': unpaired_cross,
                      'pair_total': pair_total, 'unmatched_penalty': penalty,
                      'score': score, 'cumulative_score': cumulative})
        if cumulative <= 0: break
    if cumulative <= 0:
        serial = abs(cumulative)
        if serial > 44: raise ValueError('terminal score is outside Mesh 00–44')
        entry = pandemonium.data()['by_serial'][serial]
    else:
        serial, entry = None, None
    return {'receipt_sha256': receipt_sha, 'aeons': aeons, 'terminal_score': cumulative,
            'terminal_mesh': serial, 'terminal_entity': entry,
            'result_state': 'MESH_TERMINAL' if entry else 'DECK_EXHAUSTED_POSITIVE'}


def card_attention(result):
    values = [0.0]*10
    for a in result['aeons']:
        for card in a['set1'] + a['set2']:
            values[card['value']] += 1.0
    total = sum(values)
    if not total: raise ValueError('empty Subdecadence reading')
    return [x/total for x in values]
