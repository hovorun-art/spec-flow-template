import { describe, expect, it } from 'vitest';
import { boardStates, withState } from './boards.mjs';

const board = `<x-dc></x-dc>
<script type="text/x-dc" data-dc-script data-props='{"step":{"editor":"enum","options":["signin","waiting"],"default":"signin"},"accent":{"editor":"color","default":"#666"},"danger":{"editor":"boolean","default":true},"$preview":{"width":390,"height":844}}'>
class Component extends DCLogic {}
</script>`;

describe('boardStates', () => {
  it('lists each enum prop with its options and default', () => {
    expect(boardStates(board)).toEqual([{ name: 'step', options: ['signin', 'waiting'], value: 'signin' }]);
  });

  it('is empty for a board without props', () => {
    expect(boardStates('<x-dc></x-dc>')).toEqual([]);
  });
});

describe('withState', () => {
  it('makes the chosen option the default the board renders with', () => {
    const changed = withState(board, { step: 'waiting' });
    expect(boardStates(changed)).toEqual([{ name: 'step', options: ['signin', 'waiting'], value: 'waiting' }]);
  });

  it('switches a boolean prop by its true or false', () => {
    expect(withState(board, { danger: 'false' })).toContain('"danger":{"editor":"boolean","default":false}');
  });

  it('ignores a prop the board does not have and an option it does not offer', () => {
    expect(withState(board, { nope: 'x', step: 'gone', danger: 'maybe' })).toBe(board);
  });
});
