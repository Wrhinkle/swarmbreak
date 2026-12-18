import { describe, expect, it } from 'vitest';
import { newSave, parseSave } from './save';
import { markWalkthroughSeen, roomExplanation } from './walkthrough';

describe('first visit walkthrough', () => {
  it('records opening the walkthrough in a save that survives a reload', () => {
    const save = newSave();
    expect(save.walkthroughSeen).toBe(false);
    markWalkthroughSeen(save);
    expect(parseSave(JSON.stringify(save)).walkthroughSeen).toBe(true);
  });
});

it('explains the choices in shops and rest rooms', () => {
  expect(roomExplanation).toMatch(/shop.*gold.*routines/i);
  expect(roomExplanation).toMatch(/rest.*heal.*30%.*upgrade.*equipped routine/i);
});
