import fs from 'node:fs/promises';
import {FileBlob,SpreadsheetFile} from '@oai/artifact-tool';
const source=process.argv[2],out=process.argv[3],caseName=process.argv[4];
if(!source||!out||!caseName)throw new Error('Usage: runtime-node build_excel_cases.mjs PRIVATE_MAIN_XLSX OUTPUT_DIRECTORY CASE_NAME');
const cases=JSON.parse(await fs.readFile(out+'/cases.json','utf8')).filter(test=>test.name===caseName);
if(cases.length!==1)throw new Error('Unknown generated case');
// Run each case in a separate process to bound workbook/WASM lifetimes.
for(const [index,test] of cases.entries()){
 const wb=await SpreadsheetFile.importXlsx(await FileBlob.load(source));
 const main=wb.worksheets.getItem('Sheet1'),virtual=wb.worksheets.getItem('虚拟做盘与逐笔追加');
 if(index===0){const png=await wb.render({sheetName:'Sheet1',range:'A1:M9',scale:1.2});await fs.writeFile(out+'/source-before.png',new Uint8Array(await png.arrayBuffer()));}
 main.getRange('A11:C2510').clear({applyTo:'contents'});main.getRange('U11:U2510').clear({applyTo:'contents'});
 virtual.getRange('A19:B518').clear({applyTo:'contents'});
 main.getRange('A11:C'+(10+test.inputs.length)).values=test.inputs.map(x=>x.slice(0,3));
 main.getRange('U11:U'+(10+test.inputs.length)).values=test.inputs.map(x=>[x[3]]);
 main.getRange('B2').values=[[2000]];main.getRange('B7').values=[[test.preview]];main.getRange('B8').values=[[test.direction]];
 main.getRange('K2:K5').values=test.current_tiers.map(x=>[x]);main.getRange('M2:M5').values=test.history_tiers.map(x=>[x]);
 if(test.targets.length)virtual.getRange('A19:B'+(18+test.targets.length)).values=test.targets;
 wb.recalculate();
 const check=await wb.inspect({kind:'table',range:'Sheet1!B1:F9',include:'values,formulas',tableMaxRows:9,tableMaxCols:5,maxChars:4000});
 await fs.writeFile(out+'/'+test.name+'-artifact-inspection.txt',check.ndjson);
 const png=await wb.render({sheetName:'Sheet1',range:'A1:M9',scale:1.2});await fs.writeFile(out+'/'+test.name+'.png',new Uint8Array(await png.arrayBuffer()));
 const file=await SpreadsheetFile.exportXlsx(wb);await file.save(out+'/'+test.name+'.xlsx');
 console.log('exported',test.name);
}
