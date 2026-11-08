// Display-only whole numbers. Original cents, 0.1 bets and 1.3x strategy factors stay unchanged.
export function whole(value){
 if(value===null||value===undefined||String(value).trim()==='')return '—';
 const raw=String(value).trim().replace(/,/g,'');
 if(!/^[+-]?\\d+(?:\\.\\d+)?$/.test(raw))return String(value);
 const negative=raw.startsWith('-');
 const number=raw.replace(/^[+-]/,'');
 const [integer,decimal='']=number.split('.');
 let rounded=BigInt(integer);
 if(decimal.length&&decimal[0]>='5')rounded+=1n;
 return (negative&&rounded!==0n?'-':'')+rounded.toLocaleString('zh-CN');
}
export function wholeText(text){
 const raw=String(text??'');
 return raw.replace(/[-+]?\\d+\\.\\d+/g,(part,index)=>{
  const before=raw.slice(0,index),after=raw.slice(index+part.length);
  if(before.endsWith('×')||after.startsWith('倍')||(part==='0.1'&&/^(记录|占位|计)/.test(after)))return part;
  return whole(part);
 });
}
