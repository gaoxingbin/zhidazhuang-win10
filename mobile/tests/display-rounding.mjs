import assert from 'node:assert/strict';
import {whole,wholeText} from '../lib/display-rounding.mjs';
for(const [input,result] of [['92.3','92'],['92.5','93'],['-92.5','-93'],['0.1','0'],['0.5','1'],['1000.99','1,001'],['-0.49','0']])assert.equal(whole(input),result);
assert.equal(wholeText('资金92.50，×1.3，0.95倍，0.1占位'),'资金93，×1.3，0.95倍，0.1占位');
console.log('PASS: mobile whole-number formatting');
