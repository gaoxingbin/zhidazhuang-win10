import assert from 'node:assert/strict';
import {orgPair} from '../src/engine.mjs';

// 金额以分为单位。故意打乱排列，确认按金额大小配对。
const losses = [
  {id:'small', profit:-13000n},
  {id:'large', profit:-15000n},
  {id:'mid', profit:-14000n},
];
const test = (profit, bet=profit) => orgPair([...losses,{id:'win',profit,bet}]);
assert.deepEqual(test(12999n).paired, []);
assert.deepEqual(test(13000n).paired, ['small','win']);
assert.deepEqual(test(14000n).paired, ['mid','win']);
assert.deepEqual(test(14999n).paired, ['mid','win']);
assert.deepEqual(test(15000n).paired, ['large','win']);
assert.deepEqual(test(18000n).paired, ['large','win']);
// 庄赢按原注额比较，抽水差额沿用原账本规则。
assert.deepEqual(test(14250n,15000n),{paired:['large','win'],adj:{small:'-137.5'}});
const rows = [...losses,{id:'a',profit:14000n},{id:'b',profit:16500n},{id:'c',profit:13000n}];
assert.deepEqual(orgPair(rows).paired,['mid','a','large','b','small','c']);
assert.deepEqual(orgPair(rows.slice(0,3)).paired,[]);
console.log('517 自动修数：不足、相等、超额、排序、连续配对、庄佣金差额、撤销通过');
