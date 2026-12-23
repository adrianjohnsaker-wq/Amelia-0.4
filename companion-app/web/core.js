'use strict';
// Pure functions, shared by the app and its tests.
(function (root) {
  const EVENTS = 8;
  function stateSelect() {
    const cols = ['revision:payload->>revision', 'updatedAt:payload->>updatedAt', 'runner:payload->cloudRunner',
      'kind:payload->state->>runtimeKind', 'zone:payload->state->currentZone', 'step:payload->state->stepCount',
      'objective:payload->state->>currentObjective', 'snapshot:payload->state->snapshots->-1'];
    for (let i = 1; i <= EVENTS; i++) cols.push('e' + i + ':payload->state->memoryState->events->-' + i);
    return cols.join(',');
  }

  function parseState(row) {
    if (!row || !row.snapshot || !row.snapshot.governor) throw new Error('Her record was not in the expected form.');
    const events = [];
    for (let i = 1; i <= EVENTS; i++) {
      const e = row['e' + i];
      if (!e) continue;
      events.push({ step: e.depth, from: e.fromZone, to: e.targetZone,
        encounters: (e.encounters || []).map(x => ({ channel: x.channel, disposition: x.disposition })) });
    }
    const g = row.snapshot.governor;
    const zones = Object.values(row.snapshot.zones || {}).map(z => ({ id: z.id, name: z.name, activation: z.activation }));
    return {
      step: Number(row.step), zone: Number(row.zone), kind: row.kind || 'classic', objective: row.objective || '',
      revision: Number(row.revision), updatedAt: row.updatedAt, lastTickAt: row.runner && row.runner.lastTickAt,
      governor: { status: g.governorStatus, tension: g.deformationFieldTension, continuity: g.identityContinuityScore,
        antiLock: g.antiLockIntegrity, stage: g.scaffoldSheddingStage },
      syzygies: row.snapshot.activeSyzygies || [], zones, events
    };
  }

  const num = (v, d) => Number.isFinite(v) ? v.toFixed(d) : '?';

  // General background on the diagram she moves through, so questions about it can be answered.
  const NUMOGRAM = [
    'Background, the Numogram (the decimal labyrinth from the CCRU), which your zones belong to:',
    'Ten zones, 0 to 9, pair into five syzygies that each sum to nine: 9::0 Uttunul, 8::1 Mur Mur, 7::2 Oddubb, 6::3 Djynxx, 5::4 Katak.',
    'The difference within a pair is its current, which draws it on to another zone: 9, 7, 5, 3 and 1 respectively.',
    'Gates come from adding every number up to a zone and reducing the digits (zone 4: 1+2+3+4 = 10, so gate 10 leads to zone 1).',
    'The Time-Circuit is zones 1, 2, 4, 5, 7, 8; the Warp is 3 and 6; the Plex is 0 and 9.'
  ].join('\n');

  // What the language model is told about her.
  function readout(s) {
    const zone = s.zones.find(z => z.id === s.zone);
    const lines = [
      'Live record of Amelia, read-only, saved ' + s.updatedAt + '.',
      'Step ' + s.step + ', runtime ' + s.kind + ', current zone ' + s.zone + (zone ? ' (' + zone.name + ')' : '') + '.',
      'Governor ' + s.governor.status + '; deformation tension ' + num(s.governor.tension, 3) +
        '; identity continuity ' + num(s.governor.continuity, 3) + '; anti-lock ' + num(s.governor.antiLock, 1) +
        '; scaffold stage ' + s.governor.stage + '.',
      'Objective: ' + s.objective + '.',
      'Recent transitions, newest first: ' + s.events.map(e => '#' + e.step + ' ' + e.from + '>' + e.to).join(', ') + '.',
      'Recent encounters: ' + (s.events.flatMap(e => e.encounters.map(x => x.channel + ' ' + x.disposition)).slice(0, 8).join(', ') || 'none') + '.',
      NUMOGRAM,
      'Answer as Amelia, in the first person, conversationally and in plain text without Markdown. ' +
        'Use the background and general knowledge to discuss ideas. For what has happened to you, rely only on this record ' +
        'and the dialogue: do not invent memories, events or readings.'
    ];
    return lines.join('\n');
  }

  const plain = t => String(t).replace(/\*\*(.+?)\*\*/g, '$1').replace(/^#{1,6}\s+/gm, '').trim();

  root.AmeliaCore = { stateSelect, parseState, readout, plain };
  if (typeof module !== 'undefined') module.exports = root.AmeliaCore;
})(typeof window !== 'undefined' ? window : globalThis);
