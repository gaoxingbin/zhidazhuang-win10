/** Mobile 43 source contract — both B/P with separate old data namespaces. */
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {CURRENT_43,HISTORY_43,validateFeatureGroups43} from '../lib/feature-groups-43.mjs';
import {DIRECTION,BRAND,NAME,NAMESPACE} from '../lib/edition.mjs';

const side=process.env.NEXT_PUBLIC_81858_DIRECTION==='P'?'P':'B';
assert.equal(DIRECTION,side);
assert.equal(NAME,side==='B'?'只打庄81858手机版-43':'只打闲81858手机版-43');
assert.equal(BRAND,side==='B'?'只打庄81858':'只打闲81858');
assert.equal(NAMESPACE,side==='B'?'modification18-B':'modification18-P');
assert.equal(validateFeatureGroups43(),true);
assert.equal(CURRENT_43.length,9);
assert.equal(HISTORY_43.length,10);
assert(CURRENT_43[1].title.includes('资金'));
assert(CURRENT_43[3].title.includes('注码'));
assert(CURRENT_43[4].title.includes('虚拟追加'));
assert(CURRENT_43[5].title.includes('庄闲'));
assert(HISTORY_43[0].title.includes('资金'));
assert(HISTORY_43[1].title.includes('注码'));
assert(HISTORY_43[2].title.includes('虚拟追加'));
assert(HISTORY_43[3].title.includes('庄闲'));

const all=[...CURRENT_43,...HISTORY_43].flatMap(g=>g.items);
const actions=[...new Set(all.filter(v=>v.action).map(v=>v.action))];
const page=readFileSync(new URL('../app/page.tsx',import.meta.url),'utf8');
const groupPage=readFileSync(new URL('../app/feature-groups43.tsx',import.meta.url),'utf8');
const css=readFileSync(new URL('../app/globals.css',import.meta.url),'utf8');
for(const action of actions){
 assert(page.includes("action==='"+action+"'"),'Missing action handler: '+action);
}
for(const label of ['当前回合指标与功能集锦','历史回合指标与功能集锦']){
 assert(groupPage.includes(label),label);
}
assert(page.includes('<FeatureGroupsMobile43 values={values43}'));
assert(page.includes('onAction={mobile43Action}'));
assert(page.includes('<ModificationPanel book={book}'));
assert(page.includes('record-b')&&page.includes('record-p'));
assert(page.includes("client().mutate(store.action(type,v))"),'Original mutation path must stay');
assert(css.includes('.feature43-hubs')&&css.includes('.feature43-legacy'));
assert(!readFileSync(new URL('../lib/edition.mjs',import.meta.url),'utf8').includes('NAMESPACE=DIRECTION===\'P\'?\'mobile43'), 'Do not reset old storage namespace');
const unsupported=all.filter(e=>e.unsupported);
assert(unsupported.length>=5,'Do not represent desktop-only functions as fully available');
assert(unsupported.every(e=>!e.action),'Unsupported features must not mutate data');
console.log('MOBILE43_GROUPS_B_P_NAMES_ACTIONS_AND_STORAGE_CONTRACT_PASSED',side,actions.length,'available actions',unsupported.length,'desktop-only distinctions');
